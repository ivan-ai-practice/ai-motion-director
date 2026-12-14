#!/usr/bin/env python3
"""
Local Sony ZV-E10 Studio Camera Bridge:
- Holds a single USB PTP/SDIO session via pysonycam.
- Serves live MJPEG preview + Pro Studio UI (RGB Parade, Vectorscope + Skin Tone Line, Waveform IRE, 9:16 Vertical Safe Frame).
- Accurate focal length calibration for Sony E PZ 16-50mm via physical aperture stops.
- Real ZV-E10 Color Temp (0xD20F) & Tint G-M (0xD210) control.
"""

from contextlib import asynccontextmanager
from pathlib import Path
import subprocess
import threading
import time
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, Response, StreamingResponse
from pydantic import BaseModel
from pysonycam import (
    DeviceProperty,
    ExposureMode,
    FocusMode,
    PictureProfileSlot,
    SonyCamera,
    WhiteBalance,
    format_value,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FRAMING_REF_PATH = REPO_ROOT / "knowledge" / "assets" / "sony-zve10-framing-ref.jpg"


class CameraController:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cam: Optional[SonyCamera] = None
        self._last_frame: Optional[bytes] = None
        self._last_frame_ts: float = 0.0
        self._recording: bool = False
        self._rec_started_ts: Optional[float] = None
        self._connect_error: Optional[str] = None
        self._calibrated_mm: Optional[float] = None

    def connect(self) -> None:
        with self._lock:
            self._connect_locked()

    def _connect_locked(self) -> None:
        if self._cam is not None:
            return
        try:
            subprocess.run(
                ["killall", "-9", "ptpcamerad", "mscamerad-xpc", "PTPCamera"],
                stderr=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
            )
            cam = SonyCamera()
            cam.connect()
            cam.authenticate()
            for _ in range(10):
                props = cam.get_all_properties()
                lv = props.get(0xD221)
                if lv and lv.current_value == 1:
                    break
                time.sleep(0.2)
            self._cam = cam
            self._connect_error = None
        except Exception as e:
            self._connect_error = str(e)
            self._cam = None
            raise

    def disconnect(self) -> None:
        with self._lock:
            if self._cam is not None:
                try:
                    self._cam.disconnect()
                except Exception:
                    pass
                self._cam = None

    def _ensure(self) -> SonyCamera:
        if self._cam is None:
            self._connect_locked()
        assert self._cam is not None
        return self._cam

    def get_frame(self) -> Optional[bytes]:
        with self._lock:
            try:
                cam = self._ensure()
                frame = cam.get_liveview_frame()
                if frame:
                    self._last_frame = frame
                    self._last_frame_ts = time.time()
                return frame or self._last_frame
            except Exception as e:
                self._connect_error = str(e)
                return self._last_frame

    def _estimate_mm_from_aperture(self, aperture_raw: Optional[int]) -> Optional[str]:
        if self._calibrated_mm is not None:
            return f"~{self._calibrated_mm:.0f} мм"
        if aperture_raw is None:
            return None
        if aperture_raw <= 350:
            return "16–18 мм"
        if aperture_raw <= 400:
            return "19–23 мм"
        if aperture_raw <= 450:
            return "24–28 мм"
        if aperture_raw <= 500:
            return "29–35 мм"
        return "36–50 мм"

    def get_status(self) -> dict[str, Any]:
        with self._lock:
            try:
                cam = self._ensure()
                props = cam.get_all_properties()
                keys = [
                    ("iso", DeviceProperty.ISO),
                    ("aperture", DeviceProperty.F_NUMBER),
                    ("shutter_speed", DeviceProperty.SHUTTER_SPEED),
                    ("white_balance", DeviceProperty.WHITE_BALANCE),
                    ("color_temp", DeviceProperty.COLOR_TEMP),
                    ("wb_gm", DeviceProperty.WB_GM),
                    ("wb_ab", DeviceProperty.WB_AB),
                    ("exposure_compensation", DeviceProperty.EXPOSURE_COMPENSATION),
                    ("focus_mode", DeviceProperty.FOCUS_MODE),
                    ("exposure_mode", DeviceProperty.EXPOSURE_MODE),
                    ("zoom_scale", DeviceProperty.ZOOM_SCALE),
                ]
                out: dict[str, Any] = {
                    "connected": True,
                    "recording": self._recording,
                    "rec_elapsed_sec": int(time.time() - self._rec_started_ts) if (self._recording and self._rec_started_ts) else 0,
                    "liveview_ready": bool(props.get(0xD221) and props[0xD221].current_value == 1),
                    "last_frame_age_sec": round(time.time() - self._last_frame_ts, 2) if self._last_frame_ts else None,
                    "has_framing_ref": FRAMING_REF_PATH.exists(),
                }
                for name, dp in keys:
                    if dp in props:
                        p = props[dp]
                        out[name] = format_value(dp, p.current_value)
                        out[f"{name}_raw"] = p.current_value
                out["estimated_mm"] = self._estimate_mm_from_aperture(out.get("aperture_raw"))
                return out
            except Exception as e:
                self._connect_error = str(e)
                return {"connected": False, "error": str(e)}

    def get_wb_debug(self) -> dict[str, Any]:
        with self._lock:
            cam = self._ensure()
            props = cam.get_all_properties()
            res: dict[str, Any] = {}
            for name in ("WHITE_BALANCE", "COLOR_TEMP", "WB_PRESET_COLOR_TEMP", "WB_GM", "WB_AB"):
                dp = getattr(DeviceProperty, name)
                if dp in props:
                    p = props[dp]
                    res[name] = {
                        "current": p.current_value,
                        "data_type": getattr(p, "data_type", None),
                        "allowed_sample": list(p.allowed_values)[:12] if getattr(p, "allowed_values", None) else None,
                        "range": (getattr(p, "min_value", None), getattr(p, "max_value", None), getattr(p, "step_value", None)),
                    }
            return res

    def _apply_settings_locked(self, cam: SonyCamera, req: "SettingsRequest") -> dict[str, Any]:
        applied: dict[str, Any] = {}
        if req.exposure_mode is not None:
            em_key = req.exposure_mode.upper().replace(" ", "_")
            if hasattr(ExposureMode, em_key):
                target_em = getattr(ExposureMode, em_key)
                cur_props = cam.get_all_properties()
                cur_em = cur_props.get(DeviceProperty.EXPOSURE_MODE)
                if not cur_em or cur_em.current_value != target_em:
                    cam.set_exposure_mode(target_em)
                    time.sleep(0.55)
                applied["exposure_mode"] = em_key
            else:
                raise ValueError(f"Unknown exposure_mode: {req.exposure_mode}")
        if req.picture_profile is not None:
            pp_key = req.picture_profile.upper().replace(" ", "_")
            if hasattr(PictureProfileSlot, pp_key):
                cam.set_picture_profile(getattr(PictureProfileSlot, pp_key))
                applied["picture_profile"] = pp_key
            else:
                raise ValueError(f"Unknown picture_profile: {req.picture_profile}")
        if req.iso is not None:
            if isinstance(req.iso, str) and req.iso.upper() == "AUTO":
                cam.set_iso(0)
            else:
                cam.set_iso(int(req.iso))
            applied["iso"] = req.iso
        if req.aperture is not None:
            cam.set_aperture(float(req.aperture))
            applied["aperture"] = req.aperture
        if req.shutter_speed is not None:
            if isinstance(req.shutter_speed, str) and "/" in req.shutter_speed:
                num, den = req.shutter_speed.split("/", 1)
                code = (int(num) << 16) | int(den)
                cam.set_shutter_speed(code)
            else:
                cam.set_shutter_speed(int(req.shutter_speed))
            time.sleep(0.15)
            applied["shutter_speed"] = req.shutter_speed
        if req.exposure_compensation is not None:
            cam.set_exposure_compensation(float(req.exposure_compensation))
            applied["exposure_compensation"] = req.exposure_compensation
        if req.white_balance is not None:
            wb_key = req.white_balance.upper().replace(" ", "_")
            if hasattr(WhiteBalance, wb_key):
                cam.set_white_balance(getattr(WhiteBalance, wb_key))
                applied["white_balance"] = wb_key
                time.sleep(0.15)
            else:
                raise ValueError(f"Unknown white_balance: {req.white_balance}")
        if req.color_temp is not None:
            kelvin = max(2500, min(9900, int(req.color_temp)))
            # ZV-E10 uses DeviceProperty.COLOR_TEMP (0xD20F, uint16)
            try:
                cam.set_property(DeviceProperty.COLOR_TEMP, kelvin, size=2)
            except Exception:
                cam.set_wb_preset_color_temp(kelvin)
            applied["color_temp"] = kelvin
        if req.wb_gm is not None:
            # Sony ZV-E10 WB_GM (0xD210): uint8 centered at 192 (0xC0).
            val = int(req.wb_gm)
            raw_gm = (192 + val) if -30 <= val <= 30 else max(0, min(255, val))
            cam.set_property(DeviceProperty.WB_GM, raw_gm, size=1)
            applied["wb_gm"] = val
            applied["wb_gm_raw"] = raw_gm
        if req.wb_ab is not None:
            val = int(req.wb_ab)
            raw_ab = (192 + val) if -30 <= val <= 30 else max(0, min(255, val))
            cam.set_property(DeviceProperty.WB_AB, raw_ab, size=1)
            applied["wb_ab"] = val
            applied["wb_ab_raw"] = raw_ab
        if req.focus_mode is not None:
            fm_key = req.focus_mode.upper().replace("-", "_")
            if hasattr(FocusMode, fm_key):
                cam.set_focus_mode_setting(getattr(FocusMode, fm_key))
                applied["focus_mode"] = fm_key
            else:
                raise ValueError(f"Unknown focus_mode: {req.focus_mode}")
        return applied

    def apply_settings(self, req: "SettingsRequest") -> dict[str, Any]:
        with self._lock:
            cam = self._ensure()
            return self._apply_settings_locked(cam, req)

    def zoom(self, direction: str, duration: float = 0.25) -> dict[str, Any]:
        with self._lock:
            cam = self._ensure()
            self._calibrated_mm = None
            if direction == "in":
                cam.zoom_in()
                time.sleep(max(0.05, min(duration, 3.0)))
                cam.zoom_stop()
            elif direction == "out":
                cam.zoom_out()
                time.sleep(max(0.05, min(duration, 3.0)))
                cam.zoom_stop()
            elif direction == "stop":
                cam.zoom_stop()
            else:
                raise ValueError(f"Unknown zoom direction: {direction}")
            return {"ok": True, "direction": direction, "duration": duration}

    def zoom_hold(self, direction: str) -> dict[str, Any]:
        with self._lock:
            cam = self._ensure()
            self._calibrated_mm = None
            if direction == "in":
                cam.zoom_in()
            elif direction == "out":
                cam.zoom_out()
            elif direction == "stop":
                cam.zoom_stop()
            else:
                raise ValueError(f"Unknown zoom direction: {direction}")
            return {"ok": True, "direction": direction}

    def _read_aperture_raw(self, cam: SonyCamera) -> Optional[int]:
        props = cam.get_all_properties()
        p = props.get(DeviceProperty.F_NUMBER)
        if p and p.current_value is not None:
            return int(p.current_value)
        return None

    def _nudge_zoom(self, cam: SonyCamera, direction: str, sec: float) -> Optional[int]:
        if direction == "in":
            cam.zoom_in()
        else:
            cam.zoom_out()
        time.sleep(sec)
        cam.zoom_stop()
        time.sleep(0.14)
        return self._read_aperture_raw(cam)

    def _zoom_to_mm_locked(self, cam: SonyCamera, target_mm: float) -> dict[str, Any]:
        target = max(16.0, min(50.0, float(target_mm)))
        try:
            cam.set_aperture(3.5)
            time.sleep(0.18)
        except Exception:
            pass

        if target <= 16.5:
            self._nudge_zoom(cam, "out", 1.8)
            self._calibrated_mm = 16.0
            return {"ok": True, "target_mm": target, "current_mm": 16.0, "aperture_raw": self._read_aperture_raw(cam)}

        ap = self._read_aperture_raw(cam) or 400
        if ap < 450:
            for _ in range(18):
                ap = self._nudge_zoom(cam, "in", 0.14) or ap
                if ap >= 450:
                    break
        else:
            for _ in range(22):
                ap = self._nudge_zoom(cam, "out", 0.16) or ap
                if ap <= 400:
                    break
            for _ in range(8):
                ap = self._nudge_zoom(cam, "in", 0.11) or ap
                if ap >= 450:
                    break

        delta_mm = target - 24.0
        if abs(delta_mm) >= 0.4:
            direction = "in" if delta_mm > 0 else "out"
            dur = min(1.5, max(0.06, abs(delta_mm) * 0.075))
            ap = self._nudge_zoom(cam, direction, dur) or ap

        self._calibrated_mm = round(target, 1)
        return {"ok": True, "target_mm": target, "current_mm": self._calibrated_mm, "aperture_raw": ap}

    def zoom_to_mm(self, target_mm: float) -> dict[str, Any]:
        with self._lock:
            cam = self._ensure()
            return self._zoom_to_mm_locked(cam, target_mm)

    def apply_studio_preset(self, target_mm: float = 24.0, color_temp: int = 4100, wb_gm: int = -4, iso: int = 500) -> dict[str, Any]:
        with self._lock:
            cam = self._ensure()
            applied = self._apply_settings_locked(
                cam,
                SettingsRequest(
                    exposure_mode="MOVIE_M",
                    picture_profile="OFF",
                    shutter_speed="1/50",
                    iso=iso,
                    white_balance="COLOR_TEMP",
                    color_temp=color_temp,
                    wb_gm=wb_gm,
                    focus_mode="AF_C",
                ),
            )
            zoom_res = self._zoom_to_mm_locked(cam, target_mm)
            return {"ok": True, "applied": applied, "zoom": zoom_res}

    def record(self, action: str) -> dict[str, Any]:
        with self._lock:
            cam = self._ensure()
            if action == "start":
                cam.start_movie()
                self._recording = True
                self._rec_started_ts = time.time()
            elif action == "stop":
                cam.stop_movie()
                self._recording = False
                self._rec_started_ts = None
            elif action == "toggle":
                if self._recording:
                    cam.stop_movie()
                    self._recording = False
                    self._rec_started_ts = None
                else:
                    cam.start_movie()
                    self._recording = True
                    self._rec_started_ts = time.time()
            else:
                raise ValueError(f"Unknown action: {action}")
            return {"ok": True, "action": action, "recording": self._recording}


controller = CameraController()


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        controller.connect()
    except Exception:
        pass
    yield
    controller.disconnect()


app = FastAPI(title="Sony ZV-E10 Studio Bridge", lifespan=lifespan)


class SettingsRequest(BaseModel):
    iso: Optional[Any] = None
    aperture: Optional[float] = None
    shutter_speed: Optional[Any] = None
    exposure_compensation: Optional[float] = None
    white_balance: Optional[str] = None
    color_temp: Optional[int] = None
    wb_gm: Optional[int] = None
    wb_ab: Optional[int] = None
    focus_mode: Optional[str] = None
    exposure_mode: Optional[str] = None
    picture_profile: Optional[str] = None


@app.get("/api/status")
def api_status() -> dict[str, Any]:
    return controller.get_status()


@app.get("/api/wb-debug")
def api_wb_debug() -> dict[str, Any]:
    return controller.get_wb_debug()


@app.get("/api/snapshot")
def api_snapshot() -> Response:
    frame = controller.get_frame()
    if not frame:
        raise HTTPException(status_code=503, detail="LiveView frame unavailable")
    return Response(content=frame, media_type="image/jpeg")


@app.get("/api/framing-ref")
def api_framing_ref():
    if not FRAMING_REF_PATH.exists():
        raise HTTPException(status_code=404, detail="Framing reference not found")
    return FileResponse(str(FRAMING_REF_PATH), media_type="image/jpeg")


@app.post("/api/settings")
def api_settings(req: SettingsRequest) -> dict[str, Any]:
    try:
        applied = controller.apply_settings(req)
        return {"ok": True, "applied": applied, "status": controller.get_status()}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/preset/studio")
def api_preset_studio(mm: float = 24.0, color_temp: int = 4100, wb_gm: int = -4, iso: int = 500) -> dict[str, Any]:
    try:
        res = controller.apply_studio_preset(target_mm=mm, color_temp=color_temp, wb_gm=wb_gm, iso=iso)
        res["status"] = controller.get_status()
        return res
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/record/{action}")
def api_record(action: str) -> dict[str, Any]:
    try:
        return controller.record(action)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/zoom/hold/{direction}")
def api_zoom_hold(direction: str) -> dict[str, Any]:
    try:
        return controller.zoom_hold(direction)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/zoom/focal/{target_mm}")
def api_zoom_focal(target_mm: float) -> dict[str, Any]:
    try:
        return controller.zoom_to_mm(target_mm)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/zoom/{direction}")
def api_zoom(direction: str, duration: float = 0.25) -> dict[str, Any]:
    try:
        return controller.zoom(direction, duration)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def _mjpeg_generator():
    while True:
        frame = controller.get_frame()
        if frame:
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
            )
        time.sleep(0.04)


@app.get("/stream")
def stream():
    return StreamingResponse(
        _mjpeg_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )


HTML_UI = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Sony ZV-E10 Studio Pro · Scopes</title>
  <style>
    :root {
      --bg: #0b0d10;
      --panel: #13161c;
      --card: #1a1e26;
      --border: #272c38;
      --text: #f3f5f8;
      --muted: #8b95a7;
      --accent: #f59e0b;
      --green: #22c55e;
      --red: #ef4444;
      --blue: #38bdf8;
      --magenta: #e879f9;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg); color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif;
      height: 100vh; display: flex; flex-direction: column; overflow: hidden;
      user-select: none;
    }
    header {
      height: 48px; padding: 0 14px; background: var(--panel);
      border-bottom: 1px solid var(--border);
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
      flex-shrink: 0;
    }
    .brand { display: flex; align-items: center; gap: 9px; font-weight: 600; font-size: 14px; }
    .dot { width: 10px; height: 10px; border-radius: 50%; background: var(--green); box-shadow: 0 0 8px rgba(34,197,94,.6); }
    .dot.off { background: #64748b; box-shadow: none; }
    .dot.rec { background: var(--red); box-shadow: 0 0 12px var(--red); animation: pulse 1s infinite; }
    @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.35} }
    .rec-badge {
      display: none; align-items: center; gap: 6px; padding: 3px 10px;
      border-radius: 999px; background: rgba(239,68,68,.18); border: 1px solid rgba(239,68,68,.5);
      color: #fca5a5; font-size: 12px; font-weight: 700; font-variant-numeric: tabular-nums;
    }
    .rec-badge.on { display: inline-flex; }
    .pills { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    .pill {
      padding: 3px 8px; border-radius: 6px; background: var(--card); border: 1px solid var(--border);
      font-size: 11px; color: var(--muted); font-variant-numeric: tabular-nums;
    }
    .pill b { color: var(--text); font-weight: 600; margin-left: 4px; }
    .pill.hi b { color: var(--accent); }

    .workspace { flex: 1; display: flex; min-height: 0; }
    .left-col { flex: 1; display: flex; flex-direction: column; min-width: 0; min-height: 0; }
    .viewport {
      flex: 1; display: flex; align-items: center; justify-content: center;
      padding: 10px; position: relative; background: #07080a; min-height: 0;
    }
    .stage {
      position: relative; display: inline-flex; max-width: 100%; max-height: 100%;
      border-radius: 10px; overflow: hidden; box-shadow: 0 16px 48px rgba(0,0,0,.65);
      border: 1px solid var(--border);
    }
    .stage img.live {
      max-width: 100%; max-height: 100%; object-fit: contain; display: block; background: #000;
      transition: transform .15s ease;
    }
    .stage.mirrored img.live, .stage.mirrored img.ref-overlay { transform: scaleX(-1); }
    .ref-overlay {
      position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover;
      pointer-events: none; opacity: 0; transition: opacity .15s ease;
    }
    .grid-overlay, .vert-overlay { position: absolute; inset: 0; pointer-events: none; }
    .hidden { display: none !important; }
    .g-line { position: absolute; background: rgba(255,255,255,.2); }
    .g-vcenter { left: 50%; top: 0; bottom: 0; width: 2px; transform: translateX(-1px); background: rgba(34,197,94,.7); }
    .g-heye { top: 33.33%; left: 0; right: 0; height: 2px; background: rgba(56,189,248,.6); }
    .g-h2 { top: 66.66%; left: 0; right: 0; height: 1px; }
    .g-v1 { left: 33.33%; top: 0; bottom: 0; width: 1px; }
    .g-v2 { left: 66.66%; top: 0; bottom: 0; width: 1px; }
    .eye-dot {
      position: absolute; left: 50%; top: 33.33%; width: 10px; height: 10px;
      border-radius: 50%; border: 2px solid var(--green); transform: translate(-50%,-50%);
    }

    /* 9:16 Vertical crop overlay inside 16:9 frame (width = 31.64% of 16:9 width) */
    .v-mask-l { position: absolute; left: 0; top: 0; bottom: 0; width: 34.18%; background: rgba(0,0,0,.58); }
    .v-mask-r { position: absolute; right: 0; top: 0; bottom: 0; width: 34.18%; background: rgba(0,0,0,.58); }
    .v-frame {
      position: absolute; left: 34.18%; right: 34.18%; top: 0; bottom: 0;
      border-left: 2px solid var(--accent); border-right: 2px solid var(--accent);
    }
    .v-motion-zone {
      position: absolute; left: 0; right: 0; top: 0; height: 42%;
      border-bottom: 2px dashed rgba(56,189,248,.85);
      background: rgba(56,189,248,.08);
      display: flex; align-items: flex-start; justify-content: center; padding-top: 8px;
      font-size: 11px; font-weight: 700; color: #7dd3fc; letter-spacing: .04em; text-shadow: 0 1px 4px #000;
    }

    /* Pro Scopes bar */
    .scopes-bar {
      height: 176px; flex-shrink: 0; background: #0e1015; border-top: 1px solid var(--border);
      display: grid; grid-template-columns: 1fr 180px 1fr; gap: 10px; padding: 8px 12px;
    }
    .scope-box {
      background: #07090c; border: 1px solid #222733; border-radius: 8px;
      position: relative; overflow: hidden; display: flex; flex-direction: column;
    }
    .scope-lbl {
      position: absolute; top: 5px; left: 8px; font-size: 10px; font-weight: 700;
      color: #94a3b8; letter-spacing: .05em; z-index: 2; pointer-events: none;
      text-shadow: 0 1px 2px #000;
    }
    .scope-sub {
      position: absolute; top: 5px; right: 8px; font-size: 10px; font-weight: 600;
      color: var(--accent); z-index: 2; pointer-events: none;
    }
    .scope-box canvas { width: 100%; height: 100%; display: block; }

    .toast {
      position: absolute; top: 18px; left: 50%; transform: translateX(-50%);
      background: rgba(15,18,24,.94); border: 1px solid var(--border); color: var(--text);
      padding: 7px 14px; border-radius: 999px; font-size: 12px; font-weight: 500;
      opacity: 0; pointer-events: none; transition: opacity .2s; z-index: 20;
    }
    .toast.show { opacity: 1; }

    aside {
      width: 310px; flex-shrink: 0; background: var(--panel);
      border-left: 1px solid var(--border); padding: 12px;
      display: flex; flex-direction: column; gap: 10px; overflow-y: auto;
    }
    .card {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 10px; padding: 10px; display: flex; flex-direction: column; gap: 8px;
    }
    .card-title {
      font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em;
      color: var(--muted); display: flex; justify-content: space-between; align-items: center;
    }
    .btn {
      background: #242936; color: var(--text); border: 1px solid #353c4d;
      border-radius: 8px; padding: 7px 9px; font-size: 12px; font-weight: 600;
      cursor: pointer; transition: background .12s, border-color .12s, transform .06s;
      display: inline-flex; align-items: center; justify-content: center; gap: 5px;
    }
    .btn:hover { background: #2e3546; border-color: #485168; }
    .btn:active { transform: scale(.98); }
    .btn:disabled { opacity: .5; cursor: wait; }
    .btn.primary { background: var(--accent); border-color: var(--accent); color: #111; }
    .btn.primary:hover { background: #fbbf24; }
    .btn.rec { background: #dc2626; border-color: #ef4444; color: #fff; font-size: 13px; padding: 10px; }
    .btn.rec:hover { background: #b91c1c; }
    .btn.rec.active { background: #1f2937; border-color: #ef4444; color: #fca5a5; }
    .btn.on { background: rgba(56,189,248,.2); border-color: var(--blue); color: #bae6fd; }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
    .row-5 { display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px; }
    .mm-btn { padding: 6px 3px; font-size: 11px; }
    .mm-btn.fav { border-color: var(--accent); color: #fde68a; }
    .field { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 12px; color: var(--muted); }
    select {
      background: #12151b; color: var(--text); border: 1px solid #353c4d;
      border-radius: 7px; padding: 5px 8px; font-size: 12px; font-weight: 600; width: 130px; cursor: pointer;
    }
    .slider-row { display: flex; flex-direction: column; gap: 4px; }
    .slider-hdr { display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); }
    .slider-hdr b { color: var(--text); font-variant-numeric: tabular-nums; }
    input[type="range"] { width: 100%; accent-color: var(--accent); cursor: pointer; }
    .hint { font-size: 11px; color: #64748b; line-height: 1.4; text-align: center; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span id="dot" class="dot"></span>
      <span>Sony ZV-E10 Studio Pro</span>
      <span id="recBadge" class="rec-badge">● REC <span id="recTime">00:00</span></span>
    </div>
    <div class="pills" id="pills"><span class="pill">Подключение...</span></div>
  </header>

  <div class="workspace">
    <div class="left-col">
      <div class="viewport">
        <div class="toast" id="toast">Готово</div>
        <div class="stage" id="stage">
          <img class="live" id="liveImg" src="/stream" alt="Sony ZV-E10 Live View" />
          <img class="ref-overlay" id="refOverlay" src="/api/framing-ref" alt="" />
          <div class="grid-overlay" id="gridOverlay">
            <div class="g-line g-vcenter"></div>
            <div class="g-line g-heye"></div>
            <div class="g-line g-h2"></div>
            <div class="g-line g-v1"></div>
            <div class="g-line g-v2"></div>
            <div class="eye-dot"></div>
          </div>
          <div class="vert-overlay hidden" id="vertOverlay">
            <div class="v-mask-l"></div>
            <div class="v-mask-r"></div>
            <div class="v-frame">
              <div class="v-motion-zone">ЗОНА МОУШЕНА (9:16)</div>
            </div>
          </div>
        </div>
      </div>

      <div class="scopes-bar" id="scopesBar">
        <div class="scope-box">
          <div class="scope-lbl">RGB PARADE (баланс R · G · B)</div>
          <canvas id="paradeCanvas" width="300" height="160"></canvas>
        </div>
        <div class="scope-box">
          <div class="scope-lbl">VECTORSCOPE</div>
          <div class="scope-sub" id="skinReadout">Skin —</div>
          <canvas id="vectorCanvas" width="170" height="160"></canvas>
        </div>
        <div class="scope-box">
          <div class="scope-lbl">LUMA WAVEFORM (кожа 55–70 IRE)</div>
          <div class="scope-sub" id="ireReadout">IRE —</div>
          <canvas id="waveCanvas" width="300" height="160"></canvas>
        </div>
      </div>
    </div>

    <aside>
      <button class="btn rec" id="recBtn" onclick="toggleRec()">● Начать запись (R)</button>

      <div class="row">
        <button class="btn primary" id="preset24Btn" onclick="applyPreset(24)">⚡ YouTube 24 мм</button>
        <button class="btn primary" id="preset18Btn" onclick="applyPreset(18)">📱 Shorts 18 мм</button>
      </div>

      <div class="card">
        <div class="card-title">
          <span>Зум · 16–50 мм PZ</span>
          <span id="mmBadge" style="color:var(--accent)">—</span>
        </div>
        <div class="row">
          <button class="btn" onpointerdown="holdZoom('out')" onpointerup="holdZoom('stop')" onpointerleave="holdZoom('stop')">◀ Держать −</button>
          <button class="btn" onpointerdown="holdZoom('in')" onpointerup="holdZoom('stop')" onpointerleave="holdZoom('stop')">Держать + ▶</button>
        </div>
        <div class="row">
          <button class="btn" onclick="stepZoom('out', 0.12)">Микро −</button>
          <button class="btn" onclick="stepZoom('in', 0.12)">Микро +</button>
        </div>
        <div class="row-5">
          <button class="btn mm-btn" onclick="setFocal(16)">16</button>
          <button class="btn mm-btn fav" onclick="setFocal(18)">18📱</button>
          <button class="btn mm-btn" onclick="setFocal(22)">22</button>
          <button class="btn mm-btn fav" onclick="setFocal(24)">24★</button>
          <button class="btn mm-btn" onclick="setFocal(28)">28</button>
        </div>
      </div>

      <div class="card">
        <div class="card-title">Цвет по приборам (WB + Tint)</div>
        <div class="slider-row">
          <div class="slider-hdr"><span>Температура (K)</span><b id="kelvinVal">4700K</b></div>
          <input type="range" id="kelvinSlider" min="3200" max="6500" step="100" value="4700"
            oninput="document.getElementById('kelvinVal').textContent=this.value+'K'"
            onchange="setProp({white_balance:'COLOR_TEMP', color_temp: parseInt(this.value,10)})" />
        </div>
        <div class="slider-row">
          <div class="slider-hdr"><span>Тинт Magenta ◀ · ▶ Green</span><b id="gmVal">M2</b></div>
          <input type="range" id="gmSlider" min="-14" max="14" step="1" value="-4"
            oninput="updateGmLabel(this.value)"
            onchange="setProp({wb_gm: parseInt(this.value,10)})" />
        </div>
      </div>

      <div class="card">
        <div class="card-title">Экспозиция и фокус</div>
        <div class="field">
          <span>Режим</span>
          <select id="modeSel" onchange="setProp({exposure_mode: this.value})">
            <option value="MOVIE_M">Movie (M)</option>
            <option value="MOVIE_AUTO">Movie (Auto)</option>
          </select>
        </div>
        <div class="field">
          <span>ISO</span>
          <select id="isoSel" onchange="setProp({iso: this.value})">
            <option value="AUTO">AUTO</option>
            <option value="100">100</option>
            <option value="200">200</option>
            <option value="400">400</option>
            <option value="500">500</option>
            <option value="640">640 ★</option>
            <option value="800">800</option>
            <option value="1250">1250</option>
            <option value="1600">1600</option>
          </select>
        </div>
        <div class="field">
          <span>Выдержка</span>
          <select id="shutterSel" onchange="setProp({shutter_speed: this.value})">
            <option value="1/50">1/50 ★</option>
            <option value="1/60">1/60</option>
            <option value="1/100">1/100</option>
            <option value="1/125">1/125</option>
          </select>
        </div>
        <div class="field">
          <span>Фокус</span>
          <select id="focusSel" onchange="setProp({focus_mode: this.value})">
            <option value="AF_C">AF-C ★</option>
            <option value="AF_S">AF-S</option>
            <option value="MF">MF</option>
          </select>
        </div>
      </div>

      <div class="card">
        <div class="card-title">Оверлеи и приборы</div>
        <div class="row">
          <button class="btn on" id="scopesBtn" onclick="toggleScopes()">📊 Спектры (S)</button>
          <button class="btn" id="vertBtn" onclick="toggleVert()">📱 Рамка 9:16 (V)</button>
        </div>
        <div class="row">
          <button class="btn on" id="gridBtn" onclick="toggleGrid()">Сетка (G)</button>
          <button class="btn" id="mirrorBtn" onclick="toggleMirror()">Зеркало (M)</button>
        </div>
        <div class="row">
          <button class="btn" id="refBtn" onclick="toggleRef()">Эталон (O)</button>
          <button class="btn" onclick="downloadSnap()">📸 Кадр</button>
        </div>
        <div id="refSliderWrap" class="hidden">
          <input type="range" id="refOpacity" min="10" max="80" value="35" oninput="updateRefOpacity(this.value)" />
        </div>
      </div>

      <div class="hint">
        <b>R</b> запись · <b>S</b> спектры · <b>V</b> 9:16 · <b>G</b> сетка · <b>M</b> зеркало
      </div>
    </aside>
  </div>

  <script>
    let holding = false, refOn = false, scopesOn = true, toastTimer = null;

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => t.classList.remove('show'), 2200);
    }

    function fmtTime(sec) {
      return `${String(Math.floor(sec/60)).padStart(2,'0')}:${String(sec%60).padStart(2,'0')}`;
    }

    function updateGmLabel(v) {
      const n = parseInt(v, 10);
      const txt = n === 0 ? '0' : (n < 0 ? `M${Math.abs(n/2)}` : `G${n/2}`);
      document.getElementById('gmVal').textContent = txt;
    }

    async function refreshStatus() {
      try {
        const r = await fetch('/api/status');
        const s = await r.json();
        const dot = document.getElementById('dot');
        if (!s.connected) {
          dot.className = 'dot off';
          document.getElementById('pills').innerHTML = `<span class="pill">Нет связи: ${s.error || ''}</span>`;
          return;
        }
        dot.className = s.recording ? 'dot rec' : 'dot';
        document.getElementById('recBadge').classList.toggle('on', !!s.recording);
        document.getElementById('recTime').textContent = fmtTime(s.rec_elapsed_sec || 0);
        const recBtn = document.getElementById('recBtn');
        recBtn.classList.toggle('active', !!s.recording);
        recBtn.textContent = s.recording ? '■ Остановить запись (R)' : '● Начать запись (R)';

        const kt = s.color_temp_raw ? `${s.color_temp_raw}K` : (s.white_balance || '-');
        const gmSigned = (s.wb_gm_raw !== undefined && s.wb_gm_raw !== null) ? (s.wb_gm_raw - 192) : 0;
        const gmTxt = gmSigned === 0 ? '0' : (gmSigned < 0 ? `M${Math.abs(gmSigned/2)}` : `G${gmSigned/2}`);
        const mmText = s.estimated_mm || '—';
        document.getElementById('mmBadge').textContent = `${mmText} (${s.aperture || '-'})`;

        document.getElementById('pills').innerHTML =
          `<span class="pill">Режим<b>${s.exposure_mode || '-'}</b></span>` +
          `<span class="pill hi">Фокусное<b>${mmText}</b></span>` +
          `<span class="pill">F<b>${s.aperture || '-'}</b></span>` +
          `<span class="pill">Выд.<b>${s.shutter_speed || '-'}</b></span>` +
          `<span class="pill">ISO<b>${s.iso || '-'}</b></span>` +
          `<span class="pill">WB<b>${kt} · ${gmTxt}</b></span>`;

        const active = document.activeElement;
        if (active !== document.getElementById('isoSel') && s.iso) document.getElementById('isoSel').value = String(s.iso).toUpperCase();
        if (active !== document.getElementById('shutterSel') && s.shutter_speed) document.getElementById('shutterSel').value = s.shutter_speed;
        if (active !== document.getElementById('modeSel') && s.exposure_mode) {
          document.getElementById('modeSel').value = s.exposure_mode.includes('(M)') ? 'MOVIE_M' : 'MOVIE_AUTO';
        }
        if (active !== document.getElementById('focusSel') && s.focus_mode) {
          document.getElementById('focusSel').value = s.focus_mode.replace('-', '_');
        }
        if (active !== document.getElementById('kelvinSlider') && s.color_temp_raw >= 2500) {
          document.getElementById('kelvinSlider').value = s.color_temp_raw;
          document.getElementById('kelvinVal').textContent = s.color_temp_raw + 'K';
        }
        if (active !== document.getElementById('gmSlider') && s.wb_gm_raw !== undefined) {
          document.getElementById('gmSlider').value = gmSigned;
          updateGmLabel(gmSigned);
        }
      } catch (e) {}
    }

    // --- Real-time Video Scopes (RGB Parade, Vectorscope + Skin Tone Line, Luma Waveform) ---
    const sampleCanvas = document.createElement('canvas');
    sampleCanvas.width = 160; sampleCanvas.height = 90;
    const sampleCtx = sampleCanvas.getContext('2d', { willReadFrequently: true });
    const paradeCtx = document.getElementById('paradeCanvas').getContext('2d');
    const vectorCtx = document.getElementById('vectorCanvas').getContext('2d');
    const waveCtx = document.getElementById('waveCanvas').getContext('2d');

    function drawScopes() {
      if (!scopesOn) return;
      const img = document.getElementById('liveImg');
      if (!img.complete || !img.naturalWidth) return;
      try {
        sampleCtx.drawImage(img, 0, 0, 160, 90);
        const data = sampleCtx.getImageData(0, 0, 160, 90).data;

        // 1. RGB Parade
        const pw = 300, ph = 160;
        paradeCtx.fillStyle = '#07090c';
        paradeCtx.fillRect(0, 0, pw, ph);
        paradeCtx.strokeStyle = 'rgba(255,255,255,0.08)';
        for (let g = 1; g < 4; g++) {
          const y = ph * (g / 4);
          paradeCtx.beginPath(); paradeCtx.moveTo(0, y); paradeCtx.lineTo(pw, y); paradeCtx.stroke();
        }
        // 3 columns: R (0..100), G (100..200), B (200..300)
        for (let x = 0; x < 160; x += 2) {
          const rx = Math.floor((x / 160) * 96) + 2;
          const gx = rx + 100;
          const bx = rx + 200;
          for (let y = 0; y < 90; y += 2) {
            const idx = (y * 160 + x) * 4;
            const r = data[idx], g = data[idx+1], b = data[idx+2];
            paradeCtx.fillStyle = 'rgba(255,80,80,0.35)';
            paradeCtx.fillRect(rx, ph - (r / 255) * (ph - 16) - 6, 2, 2);
            paradeCtx.fillStyle = 'rgba(80,255,110,0.35)';
            paradeCtx.fillRect(gx, ph - (g / 255) * (ph - 16) - 6, 2, 2);
            paradeCtx.fillStyle = 'rgba(80,150,255,0.38)';
            paradeCtx.fillRect(bx, ph - (b / 255) * (ph - 16) - 6, 2, 2);
          }
        }

        // 2. Vectorscope with Skin Tone Line (I-Line)
        const vw = 170, vh = 160, cx = vw / 2, cy = vh / 2 + 4, rad = 64;
        vectorCtx.fillStyle = '#07090c';
        vectorCtx.fillRect(0, 0, vw, vh);
        vectorCtx.strokeStyle = 'rgba(255,255,255,0.12)';
        vectorCtx.beginPath(); vectorCtx.arc(cx, cy, rad, 0, Math.PI * 2); vectorCtx.stroke();
        vectorCtx.beginPath(); vectorCtx.arc(cx, cy, rad * 0.5, 0, Math.PI * 2); vectorCtx.stroke();
        // Skin Tone Line (approx 123 deg in Cb/Cr space -> upper-left quadrant)
        const skinAngle = (-123 * Math.PI) / 180;
        vectorCtx.strokeStyle = 'rgba(245,158,11,0.85)';
        vectorCtx.lineWidth = 1.5;
        vectorCtx.beginPath();
        vectorCtx.moveTo(cx, cy);
        vectorCtx.lineTo(cx + Math.cos(skinAngle) * rad, cy + Math.sin(skinAngle) * rad);
        vectorCtx.stroke();
        vectorCtx.lineWidth = 1;

        let centerLumaSum = 0, centerCount = 0;
        let skinR = 0, skinG = 0, skinB = 0;
        for (let y = 0; y < 90; y += 2) {
          for (let x = 0; x < 160; x += 2) {
            const idx = (y * 160 + x) * 4;
            const r = data[idx] / 255, g = data[idx+1] / 255, b = data[idx+2] / 255;
            const cb = -0.1687 * r - 0.3313 * g + 0.5 * b;
            const cr =  0.5 * r - 0.4187 * g - 0.0813 * b;
            const px = cx + cb * rad * 2.4;
            const py = cy - cr * rad * 2.4;
            vectorCtx.fillStyle = `rgba(${data[idx]},${data[idx+1]},${data[idx+2]},0.45)`;
            vectorCtx.fillRect(px, py, 2, 2);
            // Center face zone roughly x 40-60%, y 18-45%
            if (x >= 64 && x <= 96 && y >= 16 && y <= 40) {
              centerLumaSum += (0.299 * r + 0.587 * g + 0.114 * b) * 100;
              skinR += data[idx]; skinG += data[idx+1]; skinB += data[idx+2];
              centerCount++;
            }
          }
        }
        if (centerCount > 0) {
          const ire = Math.round(centerLumaSum / centerCount);
          document.getElementById('ireReadout').textContent = `Лицо ~${ire} IRE`;
          const r = skinR/centerCount, g = skinG/centerCount, b = skinB/centerCount;
          const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn || 1;
          let hue = 0;
          if (mx === r) hue = 60 * (((g - b) / d) % 6);
          else if (mx === g) hue = 60 * ((b - r) / d + 2);
          else hue = 60 * ((r - g) / d + 4);
          if (hue < 0) hue += 360;
          document.getElementById('skinReadout').textContent = `Hue ${hue.toFixed(0)}°`;
        }

        // 3. Luma Waveform (0-100 IRE with 55-70 IRE skin band)
        const ww = 300, wh = 160;
        waveCtx.fillStyle = '#07090c';
        waveCtx.fillRect(0, 0, ww, wh);
        // 55-70 IRE green target band
        const y70 = wh - 0.70 * (wh - 16) - 6;
        const y55 = wh - 0.55 * (wh - 16) - 6;
        waveCtx.fillStyle = 'rgba(34,197,94,0.12)';
        waveCtx.fillRect(0, y70, ww, y55 - y70);
        waveCtx.strokeStyle = 'rgba(34,197,94,0.45)';
        waveCtx.beginPath(); waveCtx.moveTo(0, y70); waveCtx.lineTo(ww, y70); waveCtx.moveTo(0, y55); waveCtx.lineTo(ww, y55); waveCtx.stroke();

        waveCtx.fillStyle = 'rgba(180,235,255,0.32)';
        for (let x = 0; x < 160; x += 2) {
          const wx = Math.floor((x / 160) * ww);
          for (let y = 0; y < 90; y += 2) {
            const idx = (y * 160 + x) * 4;
            const luma = (0.299 * data[idx] + 0.587 * data[idx+1] + 0.114 * data[idx+2]) / 255;
            waveCtx.fillRect(wx, wh - luma * (wh - 16) - 6, 2, 2);
          }
        }
      } catch (e) {}
    }

    async function toggleRec() {
      const r = await fetch('/api/record/toggle', { method: 'POST' });
      const d = await r.json();
      if (!r.ok) showToast('Ошибка записи: ' + (d.detail || r.status));
      else showToast(d.recording ? 'Запись пошла' : 'Запись остановлена');
      setTimeout(refreshStatus, 250);
    }

    async function applyPreset(mm) {
      showToast(`Настраиваю пресет ${mm} мм...`);
      const r = await fetch(`/api/preset/studio?mm=${mm}&color_temp=4100&wb_gm=-4&iso=500`, { method: 'POST' });
      if (r.ok) showToast(`Пресет ${mm} мм готов`);
      if (mm <= 20 && document.getElementById('vertOverlay').classList.contains('hidden')) toggleVert();
      refreshStatus();
    }

    async function holdZoom(dir) {
      if (dir === 'stop' && !holding) return;
      holding = (dir !== 'stop');
      await fetch(`/api/zoom/hold/${dir}`, { method: 'POST' });
      if (dir === 'stop') setTimeout(refreshStatus, 200);
    }

    async function stepZoom(dir, dur) {
      await fetch(`/api/zoom/${dir}?duration=${dur}`, { method: 'POST' });
      setTimeout(refreshStatus, 200);
    }

    async function setFocal(mm) {
      showToast(`Калибрую ${mm} мм...`);
      const r = await fetch(`/api/zoom/focal/${mm}`, { method: 'POST' });
      const d = await r.json().catch(() => ({}));
      if (!r.ok) showToast('Ошибка зума: ' + (d.detail || r.status));
      else showToast(`Выставлено ~${d.current_mm} мм`);
      setTimeout(refreshStatus, 250);
    }

    async function setProp(body) {
      const r = await fetch('/api/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });
      if (r.ok) showToast('Применено');
      setTimeout(refreshStatus, 250);
    }

    function toggleScopes() {
      scopesOn = !scopesOn;
      document.getElementById('scopesBar').classList.toggle('hidden', !scopesOn);
      document.getElementById('scopesBtn').classList.toggle('on', scopesOn);
    }
    function toggleVert() {
      const on = !document.getElementById('vertOverlay').classList.toggle('hidden');
      document.getElementById('vertBtn').classList.toggle('on', on);
    }
    function toggleGrid() {
      const on = !document.getElementById('gridOverlay').classList.toggle('hidden');
      document.getElementById('gridBtn').classList.toggle('on', on);
    }
    function toggleMirror() {
      const on = document.getElementById('stage').classList.toggle('mirrored');
      document.getElementById('mirrorBtn').classList.toggle('on', on);
    }
    function toggleRef() {
      refOn = !refOn;
      document.getElementById('refBtn').classList.toggle('on', refOn);
      document.getElementById('refSliderWrap').classList.toggle('hidden', !refOn);
      document.getElementById('refOverlay').style.opacity = refOn ? (document.getElementById('refOpacity').value / 100) : 0;
    }
    function updateRefOpacity(v) {
      if (refOn) document.getElementById('refOverlay').style.opacity = v / 100;
    }
    function downloadSnap() {
      const a = document.createElement('a');
      a.href = '/api/snapshot?t=' + Date.now();
      a.download = 'zve10_' + new Date().toISOString().slice(0,19).replace(/[:T]/g,'-') + '.jpg';
      a.click();
    }

    document.addEventListener('keydown', (e) => {
      if (e.target.tagName === 'SELECT' || e.target.tagName === 'INPUT') return;
      if (e.key === 'r' || e.key === 'R') toggleRec();
      else if (e.key === 's' || e.key === 'S') toggleScopes();
      else if (e.key === 'v' || e.key === 'V') toggleVert();
      else if (e.key === 'g' || e.key === 'G') toggleGrid();
      else if (e.key === 'm' || e.key === 'M') toggleMirror();
      else if (e.key === 'o' || e.key === 'O') toggleRef();
    });

    refreshStatus();
    setInterval(refreshStatus, 1000);
    setInterval(drawScopes, 180);
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return HTML_UI


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="info")
