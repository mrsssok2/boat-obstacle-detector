const $ = (id) => document.getElementById(id);

// ===== MAHADEV WRITES THIS: confidence slider =====
// Now the confidence is fixed. Replace this with a slider.
// Hints:
//  1. index.html: which <input> type gives a slider? It needs min, max, step, a start value and a <label>.
//     Look in service/app.py to see which values the API accepts.
//  2. Here: return the slider's value. An input's value is TEXT; what must it become?
//  3. Show the number next to the slider while it moves. Which event fires on every movement?
//  4. Think: must every movement call the API again? What could you ask the API for once, and then filter here?
function getConfidence() {
  return 0.25;
}
// ===== END OF MAHADEV'S PART =====

function say(text, isError = false) {
  $("message").textContent = text;
  $("message").classList.toggle("error", isError);
}

async function callApi(path, file) {
  const form = new FormData();
  form.append("file", file);
  const reply = await fetch(`${path}?conf=${getConfidence()}`, { method: "POST", body: form });
  const body = await reply.json().catch(() => ({ error: `The server answered with code ${reply.status}.` }));
  if (!reply.ok) throw new Error(body.error);
  return body;
}

async function drawPicture(file, boxes) {
  const img = await createImageBitmap(file);
  const canvas = $("picture");
  canvas.width = img.width;
  canvas.height = img.height;
  const pen = canvas.getContext("2d");
  pen.drawImage(img, 0, 0);
  const thick = Math.max(2, img.width / 400);
  pen.lineWidth = thick;
  pen.strokeStyle = pen.fillStyle = "#ff8c00";
  pen.font = `${thick * 7}px sans-serif`;
  for (const b of boxes) {
    pen.strokeRect(b.x1, b.y1, b.x2 - b.x1, b.y2 - b.y1);
    pen.fillText(b.score.toFixed(2), b.x1, Math.max(thick * 7, b.y1 - thick * 2));
  }
  canvas.hidden = false;
  $("save").href = canvas.toDataURL("image/jpeg", 0.92);
  $("save").download = "annotated.jpg";
}

function showClip(url) {
  $("clip").src = url;
  $("clip").hidden = false;
  $("save").href = url;
  $("save").download = "annotated.mp4";
}

async function run() {
  const file = $("file").files[0];
  const isClip = file.type.startsWith("video/");
  $("run").disabled = true;
  $("result").hidden = $("picture").hidden = $("clip").hidden = true;
  say(isClip ? "Checking every frame. A long clip can take a minute or more…" : "Looking for obstacles…");
  try {
    const answer = await callApi(isClip ? "/detect/video" : "/detect", file);
    if (isClip) showClip(answer.video_url);
    else await drawPicture(file, answer.boxes);
    const n = isClip ? answer.frames.reduce((sum, f) => sum + f.boxes.length, 0) : answer.boxes.length;
    say(isClip ? `${n} boxes in ${answer.frame_count} frames.` : n ? `${n} found.` : "No obstacles found at this confidence.");
    $("json").textContent = JSON.stringify(answer, null, 2);
    $("result").hidden = false;
  } catch (e) {
    say(e.message, true);
  } finally {
    $("run").disabled = false;
  }
}

$("file").addEventListener("change", () => { $("run").disabled = !$("file").files.length; });
$("run").addEventListener("click", run);

fetch("/health")
  .then((r) => r.json())
  .then((h) => { $("health").textContent = h.ready ? `Model: ${h.model}, version ${h.version}` : "The model is not ready yet."; })
  .catch(() => { $("health").textContent = "The model service does not answer."; });
