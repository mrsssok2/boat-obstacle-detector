const $ = (id) => document.getElementById(id);

// The last picture and the API's full answer for it (all boxes from 0.01 up). Empty after a clip.
let lastFile = null;
let lastAnswer = null;

// ===== Confidence slider (written by Mahadev) =====
function getConfidence() {
    return Number($("conf").value);
}

function showConf() {
  $("confValue").textContent = getConfidence().toFixed(2);
}
$("conf").addEventListener("input", showConf);
showConf();
// ===== End of Mahadev's part =====

// Live slider: show the kept picture again, without a new API call.
$("conf").addEventListener("input", () => { if (lastFile) showPicture(); });

function say(text, isError = false) {
  $("message").textContent = text;
  $("message").classList.toggle("error", isError);
}

async function callApi(path, file) {
  const form = new FormData();
  form.append("file", file);
  const conf = path === "/detect" ? 0.01 : getConfidence();  // picture: get all boxes once, the page filters them
  const reply = await fetch(`${path}?conf=${conf}`, { method: "POST", body: form });
  const body = await reply.json().catch(() => ({ error: `The server answered with code ${reply.status}.` }));
  if (!reply.ok) throw new Error(body.error);
  return body;
}

// Show the kept picture with only the boxes that reach the slider value.
async function showPicture() {
  const file = lastFile;
  const img = await createImageBitmap(file);
  if (file !== lastFile) return;  // a new detection started while we waited
  const conf = getConfidence();
  const boxes = lastAnswer.boxes.filter((b) => b.score >= conf);
  drawPicture(img, boxes);
  say(boxes.length ? `${boxes.length} found.` : "No obstacles found at this confidence.");
  $("json").textContent = JSON.stringify({ ...lastAnswer, conf, boxes }, null, 2);
}

function drawPicture(img, boxes) {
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
  lastFile = lastAnswer = null;  // forget the old picture, so the slider cannot bring it back
  $("run").disabled = true;
  $("result").hidden = $("picture").hidden = $("clip").hidden = true;
  say(isClip ? "Checking every frame. A long clip can take a minute or more…" : "Looking for obstacles…");
  try {
    const answer = await callApi(isClip ? "/detect/video" : "/detect", file);
    if (isClip) {
      showClip(answer.video_url);
      const n = answer.frames.reduce((sum, f) => sum + f.boxes.length, 0);
      say(`${n} boxes in ${answer.frame_count} frames. For another confidence, move the slider and press Detect again.`);
      $("json").textContent = JSON.stringify(answer, null, 2);
    } else {
      lastFile = file;
      lastAnswer = answer;
      await showPicture();
    }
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
