const $ = (id) => document.getElementById(id);

// TODO A (Mahadev): two variables that keep the last picture file and its boxes (empty at the start)

// ===== MAHADEV WRITES THIS: confidence slider =====
// Now the confidence is fixed. Replace this with a slider. The HTML part is TODO 1 in index.html.
// Hints:
//  1. index.html: which <input> type gives a slider? It needs min, max, step, a start value and a <label>.
//     Look in service/app.py to see which values the API accepts.
//  2. Here: return the slider's value. An input's value is TEXT; what must it become?
//  3. Show the number next to the slider while it moves. Which event fires on every movement?
//  4. Think: must every movement call the API again? What could you ask the API for once, and then filter here?
function getConfidence() {
  // TODO 2: return the slider's value as a number, instead of this fixed one
    return Number($("conf").value);
}

function showConf() {
  $("confValue").textContent = getConfidence().toFixed(2);
}
$("conf").addEventListener("input", showConf);
showConf();

// TODO E: in the same slider listener: if a picture is kept, draw it again and update the JSON box (no API call)
// ===== END OF MAHADEV'S PART =====

function say(text, isError = false) {
  $("message").textContent = text;
  $("message").classList.toggle("error", isError);
}

async function callApi(path, file) {
  const form = new FormData();
  form.append("file", file);
  // TODO B (Mahadev): the conf in the next line: 0.01 for a picture, the slider value for a clip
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
  // TODO D (Mahadev): draw only the boxes with score >= the slider value
  for (const b of boxes) {
    pen.strokeRect(b.x1, b.y1, b.x2 - b.x1, b.y2 - b.y1);
    pen.fillText(b.score.toFixed(2), b.x1, Math.max(thick * 7, b.y1 - thick * 2));
  }
  canvas.hidden = false;
  // TODO F1 (Mahadev): nothing to type here if D is right. Why does the saved copy follow the slider?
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
  // TODO C1 (Mahadev): a new run starts: forget the kept picture and boxes
  $("run").disabled = true;
  $("result").hidden = $("picture").hidden = $("clip").hidden = true;
  say(isClip ? "Checking every frame. A long clip can take a minute or more…" : "Looking for obstacles…");
  try {
    const answer = await callApi(isClip ? "/detect/video" : "/detect", file);
    // TODO C2 (Mahadev): only for a picture: keep the file and its boxes, before drawing
    if (isClip) showClip(answer.video_url);
    else await drawPicture(file, answer.boxes);
    // TODO F2 (Mahadev): for a picture, the count and the JSON below must use only the filtered boxes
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
