(() => {
  const video = document.getElementById('enroll-video');
  const canvas = document.getElementById('enroll-canvas');
  const placeholder = document.getElementById('enroll-cam-placeholder');
  const camToggle = document.getElementById('enroll-cam-toggle');
  const captureBtn = document.getElementById('enroll-capture');
  const samplesEl = document.getElementById('enroll-samples');
  const messageEl = document.getElementById('enroll-message');
  const saveBtn = document.getElementById('enroll-save');

  const idInput = document.getElementById('enroll-id');
  const nameInput = document.getElementById('enroll-name');
  const deptInput = document.getElementById('enroll-dept');

  let stream = null;
  let sampleCount = 0;

  async function startCamera() {
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: true });
      video.srcObject = stream;
      video.style.display = 'block';
      placeholder.style.display = 'none';
      camToggle.textContent = 'Stop camera';
      captureBtn.disabled = false;
    } catch (err) {
      messageEl.textContent = 'Camera unavailable — check browser permissions.';
    }
  }

  function stopCamera() {
    if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null; }
    video.style.display = 'none';
    placeholder.style.display = 'flex';
    camToggle.textContent = 'Start camera';
    captureBtn.disabled = true;
  }

  camToggle.addEventListener('click', () => {
    if (stream) stopCamera(); else startCamera();
  });

  captureBtn.addEventListener('click', async () => {
    if (!idInput.value.trim()) {
      messageEl.textContent = 'Enter an ID before capturing a sample.';
      return;
    }
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);
    const image = canvas.toDataURL('image/jpeg', 0.9);

    captureBtn.disabled = true;
    messageEl.textContent = 'Checking for a face…';

    try {
      const res = await fetch('/people/enroll/sample', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ person_id: idInput.value.trim(), image }),
      });
      const data = await res.json();
      if (data.ok) {
        sampleCount = data.samples;
        const chip = document.createElement('span');
        chip.className = 'sample-chip';
        chip.textContent = 'Sample ' + sampleCount;
        samplesEl.appendChild(chip);
        messageEl.textContent = sampleCount < 2
          ? 'Good — capture a couple more angles for better accuracy.'
          : 'Nice, that should be enough. Add more or hit Save & train.';
      } else {
        messageEl.textContent = data.message || 'No face detected — try again.';
      }
    } catch (err) {
      messageEl.textContent = 'Could not reach the server — try again.';
    }
    captureBtn.disabled = false;
  });

  saveBtn.addEventListener('click', async () => {
    if (!idInput.value.trim() || !nameInput.value.trim() || !deptInput.value.trim()) {
      messageEl.textContent = 'Fill in ID, name, and department first.';
      return;
    }
    if (sampleCount === 0) {
      messageEl.textContent = 'Capture at least one face sample first.';
      return;
    }
    saveBtn.disabled = true;
    saveBtn.textContent = 'Saving…';

    const formData = new FormData();
    formData.append('person_id', idInput.value.trim());
    formData.append('name', nameInput.value.trim());
    formData.append('department', deptInput.value.trim());

    try {
      const res = await fetch('/people/enroll/save', { method: 'POST', body: formData });
      const data = await res.json();
      if (data.ok) {
        window.location.reload();
      } else {
        messageEl.textContent = data.message || 'Could not save — try again.';
        saveBtn.disabled = false;
        saveBtn.textContent = 'Save enrollment';
      }
    } catch (err) {
      messageEl.textContent = 'Could not reach the server — try again.';
      saveBtn.disabled = false;
      saveBtn.textContent = 'Save enrollment';
    }
  });
})();
