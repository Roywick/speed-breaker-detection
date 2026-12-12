import { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  ScanLine,
  Sun,
  Moon,
  ArrowRight,
  UploadCloud,
  Download,
  Layers,
  Scan,
  Image as Photo,
} from "lucide-react";
import { lazy, Suspense } from "react";
const Chart = lazy(() => import("./Chart"));
import "./style.css";

const api = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
const pages = ["Home", "Detect", "Research", "About"];
const page = location.pathname.split("/")[1] || "home";
const metrics = [
  ["Recall", 97],
  ["mAP@50", 97.66],
  ["mAP@50–95", 69.56],
  ["Daytime mAP@50", 96.95],
  ["Nighttime mAP@50", 99.69],
].map(([name, value]) => ({ name: String(name), value: Number(value) }));
const title =
  "Speed Breaker Detection Under Varying Environmental Conditions Using Deep Learning";
function Stats() {
  return (
    <section>
      <small>Reported research test-set metrics</small>
      <div className="metrics">
        {metrics.map((m) => (
          <div key={m.name}>
            <strong>{m.value.toFixed(2)}%</strong>
            {m.name}
          </div>
        ))}
      </div>
      <p>
        These scores describe the study’s test set. They do not measure accuracy
        on your upload.
      </p>
    </section>
  );
}
function Dataset() {
  return (
    <section>
      <h2>Inside the dataset</h2>
      <p>
        The team prepared 2,475 images for a single class, speed breaker. The
        split reserves separate images for training, validation and final
        testing.
      </p>
      <div className="flex rounded-full overflow-hidden h-3 my-5" aria-hidden>
        {[2166, 206, 103].map((n, i) => (
          <div
            key={n}
            style={{
              width: n / 24.75 + "%",
              background: ["#12bfa9", "#609aff", "#be99ff"][i],
            }}
          />
        ))}
      </div>
      <b>2,166 training　 ·　 206 validation　 ·　 103 test</b>
      <p>The test set includes 59 daytime and 44 nighttime images.</p>
    </section>
  );
}
function Home() {
  return (
    <>
      <div className="hero">
        <div>
          <small>Daffodil International University</small>
          <h1>
            Speed breaker detection <em>by day and night.</em>
          </h1>
          <p>
            Explore how YOLO11s with Neck CBAM identifies speed breakers in road
            images under changing light.
          </p>
          <div className="flex flex-wrap gap-3 mt-7">
            <a className="btn" href="/detect">
              Start Detection <ArrowRight size={18} />
            </a>
            <a className="secondary" href="/research">
              View research
            </a>
          </div>
        </div>
        <img
          src="/road.svg"
          alt="Illustration of a striped speed breaker at dusk"
        />
      </div>
      <Stats />
      <section>
        <h2>From road image to result</h2>
        <div className="cards">
          {[Photo, Layers, Scan].map((Icon, i) => (
            <article key={i}>
              <Icon />
              <h3>
                {
                  [
                    "Upload a still image",
                    "Find relevant features",
                    "Review detections",
                  ][i]
                }
              </h3>
              {
                [
                  "Choose a road photo and set the minimum confidence.",
                  "YOLO11s merges multiple scales. CBAM weights feature channels and spatial locations.",
                  "Inspect each box and confidence score, then download the annotated image.",
                ][i]
              }
            </article>
          ))}
        </div>
      </section>
      <Dataset />
      <a href="/about">
        Meet the developers · Sowrov Ray and Jannatul Bushra →
      </a>
    </>
  );
}
function Research() {
  return (
    <>
      <small>Research · E4</small>
      <h1>{title}</h1>
      <p>
        Faded paint, shadows and headlight glare can obscure the boundary
        between a raised strip and flat pavement. A detector that works in
        daylight may miss the same feature at night. This study asks whether
        attention on fused features can help locate speed breakers across
        lighting conditions.
      </p>
      <section>
        <h2>How the model works</h2>
        <div className="flow">
          {[
            "RGB input · 640×640×3",
            "YOLO11s backbone",
            "Feature fusion neck + CBAM",
            "Detection head",
            "Boxes + confidence",
          ].map((x) => (
            <b key={x}>{x}</b>
          ))}
        </div>
        <p>
          The backbone extracts patterns at several resolutions. After the first
          top-down fusion block, channel attention uses average and maximum
          responses to weight feature channels. Spatial attention then weights
          locations using a 7×7 convolution. The head reads three scales.
          Non-maximum suppression removes overlapping candidates.
        </p>
        <h3>Why Neck CBAM?</h3>
        <p>
          The team prioritized reducing misses. The reported 97% recall
          addresses that goal, while 69.56% mAP@50–95 measures how well boxes
          hold up as overlap requirements tighten.
        </p>
      </section>
      <Dataset />
      <Stats />
      <article>
        <h3>Test performance (%)</h3>
        <Suspense fallback={<p>Loading chart…</p>}>
          <Chart metrics={metrics} />
        </Suspense>
      </article>
      <section>
        <h2>Reading the results</h2>
        <p>
          Precision measures the share of predictions that match annotations.
          Recall measures the share of annotated objects found. Average
          precision summarizes the precision–recall curve. With one class,
          mAP@50 uses a minimum intersection over union of 0.50. mAP@50–95
          averages ten thresholds in steps of 0.05.
        </p>
        <p>
          The chart uses Tables 4.7 and 4.8 of the final report. Reported precision was 97.93%. A separate CPU evaluation of the supplied checkpoint on 103 images measured 96.97% precision, 97.00% recall, 98.44% mAP@50 and 69.50% mAP@50–95. The original evaluation settings were only partially documented.
        </p><p>At the app’s default threshold, one of three background images produced two false alarms. Road markings can resemble speed breakers. The 44 night images cannot establish performance on
          every road. Future tests should include new locations, adverse
          weather, hard negatives and more camera angles.
        </p>
      </section>
    </>
  );
}
function About() {
  const git = import.meta.env.VITE_GITHUB_URL;
  return (
    <>
      <small>About the team</small>
      <h1>Daffodil International University</h1>
      <p>Department of Computer Science and Engineering</p>
      <section>
        <h2>{title}</h2>
        <div className="cards">
          {[
            "Sowrov Ray and Jannatul Bushra",
            "Md. Hefzul Hossain Papon",
            "Md. Jahidul Alam",
          ].map((x, i) => (
            <article key={x}>
              <small>{["Developers", "Supervisor", "Co-supervisor"][i]}</small>
              <h3>{x}</h3>
            </article>
          ))}
        </div>
      </section>
      <h2>Acknowledgements & references</h2>
      <p>
        We thank our supervisors and department for their guidance. The project
        builds on Ultralytics YOLO11 and the attention module introduced by Woo,
        Park, Lee and Kweon.
      </p>
      <a href="https://docs.ultralytics.com/models/yolo11/">
        Ultralytics · YOLO11 ↗
      </a>
      <br />
      <a href="https://arxiv.org/abs/1807.06521">
        Woo et al. · CBAM, ECCV 2018 ↗
      </a>
      {git?.startsWith("https://github.com/") && (
        <p>
          <a href={git}>GitHub ↗</a>
        </p>
      )}
    </>
  );
}
type Result = {
  count: number;
  inference_ms: number;
  annotated: string;
  width: number;
  height: number;
  detections: { label: string; confidence: number; box: number[] }[];
};
function Detect() {
  const [file, F] = useState<File>(),
    [url, U] = useState(""),
    [score, S] = useState(0.25),
    [result, R] = useState<Result>(),
    [error, E] = useState(""),
    [busy, B] = useState(false),
    [status, H] = useState("Checking model…");
  useEffect(() => {
    fetch(api + "/health", { signal: AbortSignal.timeout(10000) })
      .then((r) => r.json())
      .then((d) =>
        H(d.ready ? "Model ready" : "Offline · awaiting verified E4 weights"),
      )
      .catch(() => H("API unavailable"));
  }, []);
  useEffect(() => {
    const u = file ? URL.createObjectURL(file) : "";
    U(u);
    return () => URL.revokeObjectURL(u);
  }, [file]);
  function choose(f?: File) {
    if (busy) return;
    R(undefined);
    E("");
    F(undefined);
    if (!f) return;
    if (
      !["image/jpeg", "image/png", "image/webp"].includes(f.type) ||
      f.size > 8388608
    )
      return E("Choose a JPEG, PNG or WebP up to 8 MiB.");
    F(f);
  }
  async function run() {
    if (!file) return;
    B(true);
    E("");
    R(undefined);
    try {
      const body = new FormData();
      body.append("file", file);
      body.append("confidence", String(score));
      const response = await fetch(api + "/api/predict", {
        method: "POST",
        body,
        signal: AbortSignal.timeout(60000),
      });
      const d = await response.json();
      if (!response.ok)
        throw Error(
          typeof d.detail === "string"
            ? d.detail
            : "Image rejected. Check your file.",
        );
      R(d);
      H("Model ready");
    } catch (e) {
      E(
        e instanceof Error && e.constructor === Error
          ? e.message
          : "Could not reach the detection service. Please retry.",
      );
    } finally {
      B(false);
    }
  }
  return (
    <>
      <small>YOLO11s + Neck CBAM · E4</small>
      <h1>Detect a speed breaker</h1>
      <p role="status">{status}</p>
      <article>
        <label
          className="drop"
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => {
            e.preventDefault();
            choose(e.dataTransfer.files[0]);
          }}
        >
          <UploadCloud />
          {file ? "Upload another image" : "Drop a road image or browse"}
          <span>JPG, JPEG, PNG, WebP · 8 MiB · 4 MP</span>
          <input
            className="sr-only"
            type="file"
            disabled={busy}
            accept=".jpg,.jpeg,.png,.webp"
            onChange={(e) => {
              choose(e.target.files?.[0]);
              e.target.value = "";
            }}
          />
        </label>
        <div className="flex flex-wrap gap-5 items-center mt-6">
          <label className="grow">
            Minimum confidence · {score.toFixed(2)}
            <input
              type="range"
              className="block w-full"
              min="0"
              max="1"
              step=".01"
              value={score}
              disabled={busy}
              onChange={(e) => {
                S(+e.target.value);
                R(undefined);
              }}
            />
          </label>
          <button disabled={!file || busy} className="btn" onClick={run}>
            {busy ? "Processing…" : "Detect Speed Breaker"}
          </button>
          <button
            disabled={busy}
            onClick={() => {
              choose();
              S(0.25);
            }}
          >
            Reset
          </button>
        </div>
        {error && <p role="alert">{error}</p>}
      </article>
      <div className="cards">
        {url && (
          <div>
            <h3>Original</h3>
            <img
              src={url}
              alt="Original upload"
              onError={() => {
                choose();
                E("Unable to read this image.");
              }}
            />
          </div>
        )}
        {result && (
          <div>
            <h3>Annotated</h3>
            <img src={result.annotated} alt="E4 detection output" />
          </div>
        )}
      </div>
      {result && (
        <article aria-live="polite">
          <h3>
            {result.count} detections · {result.inference_ms} ms ·{" "}
            {result.width} × {result.height}
          </h3>
          {!result.count && (
            <p>
              No speed breaker detected at this threshold. The model may have
              missed one. Road safety cannot be inferred.
            </p>
          )}
          {result.detections.map((d, i) => (
            <p key={i}>
              {d.label} · {(100 * d.confidence).toFixed(1)}% · [
              {d.box.map(Math.round).join(", ")}]
            </p>
          ))}
          <a
            className="btn"
            download="speed-breaker.jpg"
            href={result.annotated}
          >
            <Download size={18} />
            Download annotated image
          </a>
        </article>
      )}
    </>
  );
}
function App() {
  const [light, L] = useState(localStorage.theme === "light");
  return (
    <div className={light ? "light site" : "site"}>
      <header>
        <div className="wrap">
          <a href="/" className="brand">
            <ScanLine /> SpeedBreaker <em>AI</em>
          </a>
          <nav>
            {pages.map((x) => (
              <a
                key={x}
                aria-current={page === x.toLowerCase() ? "page" : undefined}
                href={x === "Home" ? "/" : "/" + x.toLowerCase()}
              >
                {x}
              </a>
            ))}
          </nav>
          <button
            aria-label="Toggle theme"
            onClick={() => {
              localStorage.theme = light ? "dark" : "light";
              L(!light);
            }}
          >
            {light ? <Moon /> : <Sun />}
          </button>
        </div>
      </header>
      <main className="wrap">
        {page === "detect" ? (
          <Detect />
        ) : page === "research" ? (
          <Research />
        ) : page === "about" ? (
          <About />
        ) : (
          <Home />
        )}
      </main>
      <footer className="wrap">
        This application is an academic research prototype for image-based speed
        breaker detection. It is not a certified autonomous driving or road
        safety system.
      </footer>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
