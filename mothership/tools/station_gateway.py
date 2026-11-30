"""Local API gateway over existing X:/04_STATIONS Python/NLP pipelines.

Runs a selected set of stations in one request without touching their inboxes,
outboxes, processed files, or source code. Results are candidate artifacts.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import logging
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from paper_analysis_atom import build_paper_atom
from paper_metrics import analyze as analyze_text_metrics
from script_catalog import catalog as script_catalog
from metric_inventory import build_registry as metric_registry

ROOT = Path(os.environ.get("THEOPHYSICS_STATIONS_ROOT", "X:/04_STATIONS"))
HOLDING = Path(os.environ.get("THEOPHYSICS_STATION_HOLDING", str(Path(__file__).resolve().parents[1] / "station_holding")))
STANDARD = {"exec-summary", "plain-language", "claim-extraction", "claim-classification",
            "fruits-spirit-canon", "paper-grade-composer", "paper-intelligence-suite",
            "paper-proof-grader", "reading-level-glossary", "summarizer", "youtube-fact-finder"}
DIRECT = {"article-taxonomy-classifier", "audience-level", "nabla-chi-classifier",
          "summary-quad", "topbar-tagger"}
SPECIAL = {"chi-evaluator", "convergence-tagger"}
DORMANT_CORE = {"master-equation-canon", "axioms", "coherence-discoherence"}
ALLOWED = STANDARD | DIRECT | SPECIAL | DORMANT_CORE
UNISOLATED = {"paper-grade-composer", "reading-level-glossary"}
CORE_ORDER = ["master-equation-canon", "axioms", "coherence-discoherence", "fruits-spirit-canon"]
SUITE_ROOT = ROOT / "paper-intelligence-suite.station"
ANALYZERS = {
    "text-statistics": None,
    "linguistic-depth": SUITE_ROOT / "09_LINGUISTIC_DEPTH" / "linguistic_analyzer.py",
    "idea-density": SUITE_ROOT / "10_IDEA_DENSITY" / "idea_density_analyzer.py",
    "emotion-profile": SUITE_ROOT / "08_EMOTION_PROFILE" / "emotion_analyzer.py",
    "paper-structure": Path(r"X:\Python API\paper_analyzer.py"),
    "theophysics-lexical": Path(r"X:\Python API\theophysics_scorer.py"),
    "academic-markers": Path(r"X:\Python API\academic_scorer.py"),
    "nlp-deep": Path(r"X:\Python API\nlp_analyzer.py"),
    "heartbeat": Path(r"X:\Python API\heartbeat_analyzer.py"),
}
DEFAULT_ANALYZERS = ["text-statistics", "idea-density"]
SUITE_LAYERS = {
    "07_KNOWLEDGE_GRAPHS": ("corpus_graph", "MULTI_PAPER_INPUT_REQUIRED"),
    "08_EMOTION_PROFILE": ("analyzer", "OPTIONAL_MODEL_OR_FALLBACK"),
    "09_LINGUISTIC_DEPTH": ("analyzer", "CALLABLE_DEPENDENCIES_PERMITTING"),
    "10_IDEA_DENSITY": ("analyzer", "CALLABLE_WITH_METHOD_STATUS"),
    "11_HTML_REPORT": ("renderer", "SNAPSHOT_CONTRACT_REQUIRED"),
    "12_HEARTBEAT": ("monitor", "WORKFLOW_NOT_PAPER_MEASUREMENT"),
    "13_WEB_INTAKE": ("intake", "SEPARATE_APPLICATION"),
    "14_OBSIDIAN_BRAIN_ARM": ("export", "VAULT_INPUT_REQUIRED"),
    "20_DROP_PAPER_ONLY": ("workflow", "DROP_FOLDER_ROUTE"),
    "21_DROP_BRAIN_ONLY": ("workflow", "DROP_FOLDER_ROUTE"),
    "22_DROP_BOTH_ALIGNMENT": ("workflow", "DROP_FOLDER_ROUTE"),
}
_execution_lock = threading.Lock()  # imports and station modules are not thread-safe
STATION_TIMEOUT = int(os.environ.get("THEOPHYSICS_STATION_TIMEOUT_SECONDS", "90"))
app = FastAPI(title="Theophysics Station Gateway", version="0.1.0",
              description="Local, source-preserving facade over existing station processors")


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2_000_000)
    source_name: str = "paper.md"
    paper_id: str | None = None
    stations: list[str] = Field(default_factory=lambda: list(CORE_ORDER), max_length=21)
    analyzers: list[str] = Field(default_factory=lambda: list(DEFAULT_ANALYZERS), max_length=9)


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def station_script(name: str) -> Path:
    base = ROOT / "_DORMANT" if name in DORMANT_CORE else ROOT
    return base / f"{name}.station" / "pipeline.py"


def run_analyzer(name: str, source: Path, raw: str) -> tuple[str, dict[str, Any], str | None]:
    if name == "text-statistics":
        return "SUCCEEDED", analyze_text_metrics(raw, source.name), file_sha(TOOLS_DIR / "paper_metrics.py")
    script = ANALYZERS[name]
    if script is None or not script.is_file():
        return "MISSING", {"reason": "Analyzer script is missing"}, None
    payload_path = source.parent / f"analyzer-{name}.input.json"
    result_path = source.parent / f"analyzer-{name}.result.json"
    payload_path.write_text(json.dumps({"analyzer": name, "source": str(source)}), encoding="utf-8")
    try:
        proc = subprocess.run([sys.executable, str(TOOLS_DIR / "station_gateway.py"),
                               "--worker-analyzer", str(payload_path), str(result_path)],
                              capture_output=True, text=True, timeout=STATION_TIMEOUT, check=False)
    except subprocess.TimeoutExpired:
        return "TIMED_OUT", {"reason": f"Analyzer exceeded {STATION_TIMEOUT} seconds"}, file_sha(script)
    if not result_path.exists():
        return "FAILED", {"reason": "Analyzer produced no result", "stderr_tail": proc.stderr[-1000:]}, file_sha(script)
    output = json.loads(result_path.read_text(encoding="utf-8"))
    return output["status"], output["result"], output.get("script_sha256")


def analyzer_worker(payload: dict[str, Any]) -> dict[str, Any]:
    name, source = payload["analyzer"], Path(payload["source"])
    script = ANALYZERS[name]
    if script is None:
        raise ValueError("Text statistics use the local analyzer")
    spec = importlib.util.spec_from_file_location("paper_suite_" + name.replace("-", "_"), script)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot import analyzer")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    data = module.analyze(str(source))
    if not isinstance(data, dict):
        raise ValueError("Analyzer returned non-object data")
    if name == "linguistic-depth" and not any(k.startswith("td_") or k.startswith("lr_") for k in data):
        return {"status": "DEPENDENCY_UNAVAILABLE", "result": data, "script_sha256": file_sha(script)}
    if name == "idea-density" and "idea_density_error" in data:
        return {"status": "FAILED", "result": data, "script_sha256": file_sha(script)}
    if name == "idea-density" and str(data.get("idea_density_status", "")).startswith("fallback:"):
        return {"status": "FALLBACK_ONLY", "result": data, "script_sha256": file_sha(script)}
    if name == "emotion-profile" and data.get("goemotions_status"):
        return {"status": "FALLBACK_ONLY", "result": data, "script_sha256": file_sha(script)}
    if name in {"theophysics-lexical", "academic-markers", "heartbeat"}:
        return {"status": "HEURISTIC_ONLY", "result": data, "script_sha256": file_sha(script)}
    return {"status": "SUCCEEDED", "result": data, "script_sha256": file_sha(script)}


def load_station(name: str):
    path = station_script(name)
    if not path.is_file():
        raise FileNotFoundError(f"Station pipeline missing: {name}")
    for directory in (ROOT, ROOT / "_shared", path.parent):
        if str(directory) not in sys.path:
            sys.path.insert(0, str(directory))
    module_name = "station_gateway_" + name.replace("-", "_")
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load station: {name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module, path


def run_station(name: str, source: Path, text: str, upstream: dict[str, Any]) -> tuple[str, Any, str]:
    module, script = load_station(name)
    if name in STANDARD | DORMANT_CORE:
        cfg = module.load_config()
        # Claim classification consumes the claim extraction artifact when it
        # has been produced. Other stations receive the unchanged source.
        input_path = source
        if name == "claim-classification" and "claim-extraction" in upstream:
            input_path = source.with_suffix(".claims.json")
            input_path.write_text(json.dumps(upstream["claim-extraction"], ensure_ascii=False), encoding="utf-8")
        log = logging.getLogger("station_gateway." + name)
        nlp = module.choose_nlp(input_path, cfg)
        result = module.process_one(input_path, nlp, cfg, log)
        if not isinstance(result, dict):
            raise ValueError("Station returned a non-object result")
        return ("SUCCEEDED" if result.get("success", True) else "STATION_REPORTED_FAILURE", result, file_sha(script))
    if name == "article-taxonomy-classifier":
        result = module.classify_article(source)
    elif name in {"audience-level", "summary-quad", "topbar-tagger"}:
        result = module.run_text(text, source.name)
    elif name == "nabla-chi-classifier":
        cfg = module.load_config()
        doc = {"path": source, "text": text, "title": source.stem,
               "sha256": file_sha(source), "words": len(text.split())}
        result = module.process(doc, cfg, logging.getLogger("station_gateway." + name))
    elif name == "chi-evaluator":
        # This station currently builds an LLM scoring prompt; it does not run
        # a real claim evaluation. Expose that capability without a fake grade.
        result = {"status": "PROMPT_ONLY", "prompt": module.build_prompt(text[:12000])}
    elif name == "convergence-tagger":
        cfg = module.load_config()
        tagger = Path(cfg["tagger_script"])
        registry = Path(cfg["registry_csv"])
        if not tagger.is_file() or not registry.is_file():
            return "BLOCKED_DEPENDENCY", {"reason": "Tagger script or registry is missing"}, file_sha(script)
        output_dir = source.parent / "convergence-output"
        output_dir.mkdir()
        proc = subprocess.run([sys.executable, str(tagger), "--source", str(source), "--registry", str(registry),
                               "--output", str(output_dir), "--extensions", source.suffix],
                              capture_output=True, text=True, timeout=max(5, STATION_TIMEOUT - 5), check=False)
        summaries = sorted(output_dir.glob("*_summary.json"), key=lambda p: p.stat().st_mtime)
        result = {"returncode": proc.returncode, "summary": json.loads(summaries[-1].read_text(encoding="utf-8-sig")) if summaries else None,
                  "output_files": [{"name": p.name, "sha256": file_sha(p)} for p in output_dir.iterdir() if p.is_file()],
                  "stderr_tail": proc.stderr[-1000:]}
        return ("SUCCEEDED" if proc.returncode == 0 and summaries else "FAILED"), result, file_sha(script)
    else:
        raise ValueError(f"Unsupported station: {name}")
    return "SUCCEEDED" if name != "chi-evaluator" else "PROMPT_ONLY", result, file_sha(script)


def run_isolated(name: str, source: Path, text: str, upstream: dict[str, Any]) -> tuple[str, Any, str | None]:
    """Bound one station so a stalled model never stalls the whole API job."""
    script = station_script(name)
    if not script.is_file():
        return "FAILED", {"error": "Station pipeline is missing"}, None
    if name in UNISOLATED:
        return "ADAPTER_REQUIRED", {"reason": "The station processor writes to its shared outbox; a holding-area adapter is required."}, file_sha(script)
    code = script.read_text(encoding="utf-8-sig", errors="replace")
    if name in STANDARD | DORMANT_CORE and ("api_call(" in code or "call_nlp(" in code):
        try:
            with socket.create_connection(("127.0.0.1", 8700), timeout=1):
                pass
        except OSError:
            return "BLOCKED_NLP_SERVICE", {"reason": "Required local NLP service on port 8700 is unavailable"}, file_sha(script)
    payload_path = source.parent / f"{name}.input.json"
    result_path = source.parent / f"{name}.result.json"
    payload_path.write_text(json.dumps({"name": name, "source": str(source), "text": text,
                                        "upstream": upstream}, ensure_ascii=False), encoding="utf-8")
    try:
        proc = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--worker", str(payload_path), str(result_path)],
                              capture_output=True, text=True, timeout=STATION_TIMEOUT, check=False)
    except subprocess.TimeoutExpired:
        return "TIMED_OUT", {"reason": f"Station exceeded {STATION_TIMEOUT} seconds"}, file_sha(script)
    if not result_path.exists():
        return "FAILED", {"reason": "Worker produced no result", "exit_code": proc.returncode,
                          "stderr_tail": proc.stderr[-1000:]}, file_sha(script)
    output = json.loads(result_path.read_text(encoding="utf-8"))
    return output["status"], output.get("result", {}), output.get("pipeline_sha256")


def run_request(request: AnalyzeRequest) -> dict[str, Any]:
    unknown = sorted(set(request.stations) - ALLOWED)
    if unknown:
        raise ValueError("Unknown station(s): " + ", ".join(unknown))
    if len(set(request.stations)) != len(request.stations):
        raise ValueError("Station list contains duplicates")
    bad_analyzers = sorted(set(request.analyzers) - ANALYZERS.keys())
    if bad_analyzers or len(set(request.analyzers)) != len(request.analyzers):
        raise ValueError("Unknown or repeated analyzers: " + ", ".join(bad_analyzers or request.analyzers))
    if not ROOT.is_dir():
        raise FileNotFoundError(f"Station root missing: {ROOT}")
    source_name = Path(request.source_name).name
    if not source_name or source_name in {".", ".."} or Path(source_name).suffix.lower() not in {".md", ".txt", ".html", ".htm"}:
        raise ValueError("source_name must be a Markdown, text, or HTML filename")
    job_id = uuid.uuid4().hex
    stamp = datetime.now(timezone.utc).isoformat()
    source_bytes = request.text.encode("utf-8")
    results: list[dict[str, Any]] = []
    analyzer_results: list[dict[str, Any]] = []
    upstream: dict[str, Any] = {}
    with tempfile.TemporaryDirectory(prefix="station-gateway-") as tmp:
        source = Path(tmp) / source_name
        source.write_bytes(source_bytes)
        for name in request.analyzers:
            try:
                status, data, script_hash = run_analyzer(name, source, request.text)
                analyzer_results.append({"analyzer": name, "status": status,
                                         "script_sha256": script_hash, "result": data})
            except Exception as exc:
                analyzer_results.append({"analyzer": name, "status": "FAILED",
                                         "error": type(exc).__name__ + ": " + str(exc)})
        for name in request.stations:
            try:
                status, data, script_hash = run_isolated(name, source, request.text, upstream)
                if status == "SUCCEEDED":
                    upstream[name] = data
                results.append({"station": name, "status": status, "pipeline_sha256": script_hash, "result": data})
            except Exception as exc:
                results.append({"station": name, "status": "FAILED", "error": type(exc).__name__ + ": " + str(exc)})
        convergence_files = source.parent / "convergence-output"
        if convergence_files.is_dir():
            artifact_dir = HOLDING / job_id / "convergence-tagger"
            artifact_dir.mkdir(parents=True, exist_ok=True)
            for artifact in convergence_files.iterdir():
                if artifact.is_file():
                    shutil.copy2(artifact, artifact_dir / artifact.name)
            for item in results:
                if item["station"] == "convergence-tagger":
                    item["holding_artifact_dir"] = str(artifact_dir)
                    summary = item.get("result", {}).get("summary")
                    if isinstance(summary, dict):
                        summary["scanned_sources"] = [source_name]
                        for key, old_path in (summary.get("outputs") or {}).items():
                            preserved = artifact_dir / Path(str(old_path)).name
                            if preserved.is_file():
                                summary["outputs"][key] = str(preserved)
    glyph_projection: dict[str, Any] = {"status": "NOT_RUN", "annotated_text": None, "events": []}
    if Path(source_name).suffix.lower() in {".md", ".txt"}:
        try:
            from render_reviewed_paper import glyph_prose
            annotated, events = glyph_prose(request.text)
            glyph_projection = {"status": "SUCCEEDED", "annotated_text": annotated, "events": events,
                                "source_sha256": hashlib.sha256(source_bytes).hexdigest()}
        except Exception as exc:
            glyph_projection = {"status": "FAILED", "annotated_text": None, "events": [],
                                "reason": type(exc).__name__ + ": " + str(exc)}
    elif Path(source_name).suffix.lower() in {".html", ".htm"}:
        glyph_projection["status"] = "HTML_SPAN_ADAPTER_REQUIRED"
    source_hash = hashlib.sha256(source_bytes).hexdigest()
    atom = build_paper_atom(request.paper_id, source_name, source_hash, results,
                            glyph_projection["events"], analyzer_results)
    record = {"schema_version": "station-gateway-job/0.2", "job_id": job_id, "created_at": stamp,
              "paper_id": request.paper_id, "source_name": source_name,
              "source_sha256": source_hash,
              "source_text": request.text, "station_root": str(ROOT),
              "state": "CANDIDATE_RESULTS_NOT_CANON_ADMISSION", "results": results,
              "glyph_projection": glyph_projection, "paper_atom": atom,
              "analyzer_results": analyzer_results}
    HOLDING.mkdir(parents=True, exist_ok=True)
    destination = HOLDING / f"{job_id}.json"
    temporary = destination.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(record, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    temporary.replace(destination)
    return {"job_id": job_id, "holding_path": str(destination), "source_sha256": source_hash,
            "paper_atom": atom, "glyph_projection": glyph_projection, "results": results,
            "analyzer_results": analyzer_results}


@app.get("/v1/stations")
def stations() -> dict[str, Any]:
    return {"station_root": str(ROOT), "stations": [{"name": name,
             "available": station_script(name).is_file(),
             "source_state": "DORMANT_READ_ONLY" if name in DORMANT_CORE else "ACTIVE",
             "execution_state": "ADAPTER_REQUIRED" if name in UNISOLATED else
                                "PROMPT_ONLY" if name == "chi-evaluator" else "CALLABLE_DEPENDENCIES_PERMITTING",
             "interface": "standard" if name in STANDARD | DORMANT_CORE else "direct" if name in DIRECT else "special"}
             for name in sorted(ALLOWED)]}


@app.get("/v1/analyzers")
def analyzers() -> dict[str, Any]:
    return {"analyzers": [{"name": name, "available": script is None or script.is_file(),
                            "default": name in DEFAULT_ANALYZERS,
                            "script_path": str(script) if script else str(TOOLS_DIR / "paper_metrics.py")}
                           for name, script in ANALYZERS.items()]}


@app.get("/v1/layers")
def layers() -> dict[str, Any]:
    return {"suite_root": str(SUITE_ROOT),
            "layers": [{"folder": folder, "role": role, "execution_state": state,
                        "available": (SUITE_ROOT / folder).is_dir()}
                       for folder, (role, state) in SUITE_LAYERS.items()]}


@app.get("/v1/script-catalog")
def scripts() -> dict[str, Any]:
    return script_catalog()


@app.get("/v1/metrics-registry")
def metrics_registry() -> dict[str, Any]:
    return metric_registry()


@app.post("/v1/analyzers/{name}/analyze")
def analyze_one_layer(name: str, request: AnalyzeRequest) -> dict[str, Any]:
    if name not in ANALYZERS:
        raise HTTPException(status_code=404, detail="Analyzer not found")
    return analyze(request.model_copy(update={"stations": [], "analyzers": [name]}))


@app.post("/v1/analyze")
def analyze(request: AnalyzeRequest) -> dict[str, Any]:
    if not _execution_lock.acquire(blocking=False):
        raise HTTPException(status_code=409, detail="A station job is already running")
    try:
        return run_request(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    finally:
        _execution_lock.release()


@app.get("/v1/jobs/{job_id}")
def get_job(job_id: str) -> dict[str, Any]:
    if not re.fullmatch(r"[0-9a-f]{32}", job_id):
        raise HTTPException(status_code=422, detail="Invalid job ID")
    path = HOLDING / f"{job_id}.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Job not found")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--worker", nargs=2, metavar=("INPUT", "OUTPUT"))
    parser.add_argument("--worker-analyzer", nargs=2, metavar=("INPUT", "OUTPUT"))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    if args.worker_analyzer:
        payload = json.loads(Path(args.worker_analyzer[0]).read_text(encoding="utf-8"))
        try:
            output = analyzer_worker(payload)
        except Exception as exc:
            script = ANALYZERS.get(payload["analyzer"])
            output = {"status": "FAILED", "result": {"error": type(exc).__name__ + ": " + str(exc)},
                      "script_sha256": file_sha(script) if script and script.is_file() else None}
        Path(args.worker_analyzer[1]).write_text(json.dumps(output, ensure_ascii=False, default=str), encoding="utf-8")
        return
    if args.worker:
        data = json.loads(Path(args.worker[0]).read_text(encoding="utf-8"))
        try:
            status, result, script_hash = run_station(data["name"], Path(data["source"]), data["text"], data["upstream"])
            output = {"status": status, "result": result, "pipeline_sha256": script_hash}
        except Exception as exc:
            output = {"status": "FAILED", "result": {"error": type(exc).__name__ + ": " + str(exc)},
                      "pipeline_sha256": file_sha(station_script(data['name']))}
        Path(args.worker[1]).write_text(json.dumps(output, ensure_ascii=False, default=str), encoding="utf-8")
        return
    if args.list:
        print(json.dumps(stations(), indent=2))
        return
    import uvicorn
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
