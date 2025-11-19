const micBtn = document.getElementById('mic-button');
const label = document.getElementById('mic-label');
const responseAudio = document.getElementById('responseAudio');
let mediaRecorder, audioChunks = [];

micBtn.onclick = async () => {
  if (mediaRecorder && mediaRecorder.state === "recording") {
    mediaRecorder.stop();
    micBtn.classList.remove("recording");
    label.textContent = "Processing...";
  } else {
    // start recording
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];
    mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
    mediaRecorder.onstop = async () => {
      const blob = new Blob(audioChunks, { type: 'audio/wav' });
      const fd = new FormData();
      fd.append('file', blob, 'speech.wav');
      // send to API
      const resp = await fetch('/api/upload_audio', { method: 'POST', body: fd });
      const json = await resp.json();
      // json.text contains user's transcription — then call query_text
      const textResp = await fetch('/api/query_text', {
        method: 'POST',
        body: new URLSearchParams({ query: json.text })
      });
      // If the return is audio stream, we should play it. For simplicity, the server returns audio bytes or json with text.
      // Try to detect response content-type
      const ct = textResp.headers.get('content-type') || '';
      if (ct.includes('audio')) {
        const arr = new Uint8Array(await textResp.arrayBuffer());
        const blob = new Blob([arr], { type: ct });
        responseAudio.src = URL.createObjectURL(blob);
        responseAudio.style.display = 'block';
        responseAudio.play();
        label.textContent = "Start Conversation";
      } else {
        const j = await textResp.json();
        label.textContent = j.text || "Start Conversation";
      }
    };
    mediaRecorder.start();
    micBtn.classList.add("recording");
    label.textContent = "Recording... Click again to stop.";
  }
}

// text fallback
document.getElementById('sendText').onclick = async () => {
  const text = document.getElementById('textQuery').value;
  const resp = await fetch('/api/query_text', {
    method: 'POST',
    body: new URLSearchParams({ query: text })
  });
  const ct = resp.headers.get('content-type')||'';
  if (ct.includes('audio')) {
    const arr = new Uint8Array(await resp.arrayBuffer());
    responseAudio.src = URL.createObjectURL(new Blob([arr],{type:ct}));
    responseAudio.style.display='block';
    responseAudio.play();
  } else {
    const j = await resp.json();
    label.textContent = j.text || "Done.";
  }
}
