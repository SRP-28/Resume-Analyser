/**
 * upload.js — Upload page with document-scanning animation
 */

const dropZone  = document.getElementById('dropZone');
const fileInput = document.getElementById('resumeInput');
const preview   = document.getElementById('filePreview');
const fileName  = document.getElementById('fileName');
const fileSize  = document.getElementById('fileSize');
const form      = document.getElementById('uploadForm');
const overlay   = document.getElementById('loadingOverlay');

// ── Drag & Drop ──────────────────────────────────────

['dragenter', 'dragover'].forEach(evt => {
  dropZone.addEventListener(evt, e => {
    e.preventDefault();
    e.stopPropagation();
    dropZone.classList.add('drag-over');
  });
});

['dragleave', 'drop'].forEach(evt => {
  dropZone.addEventListener(evt, e => {
    e.preventDefault();
    e.stopPropagation();
    dropZone.classList.remove('drag-over');
  });
});

dropZone.addEventListener('drop', e => {
  const files = e.dataTransfer.files;
  if (files.length > 0) {
    fileInput.files = files;
    showFilePreview(files[0]);
  }
});

dropZone.addEventListener('click', () => fileInput.click());

fileInput.addEventListener('change', () => {
  if (fileInput.files.length > 0) {
    showFilePreview(fileInput.files[0]);
  }
});

function showFilePreview(file) {
  const sizeKB = (file.size / 1024).toFixed(1);
  const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
  fileName.textContent = file.name;
  fileSize.textContent = sizeKB > 1024 ? sizeMB + ' MB' : sizeKB + ' KB';
  preview.classList.add('show');
  dropZone.querySelector('h3').textContent = 'File selected';
  dropZone.querySelector('p').textContent = 'Click to change file';
}

// ── Role Selection ───────────────────────────────────

function selectRole(input) {
  document.querySelectorAll('.role-option').forEach(el => el.classList.remove('selected'));
  input.closest('.role-option').classList.add('selected');
}

// ── Analyzing Animation ──────────────────────────────

function runAnalyzeAnimation(uploadedFileName) {
  overlay.classList.add('show');

  var docCard    = document.getElementById('docCard');
  var docLines   = document.querySelectorAll('.doc-line');
  var scanLine   = document.getElementById('scanLine');
  var scanGlow   = document.getElementById('scanGlow');
  var graphNodes = document.querySelectorAll('.graph-node');
  var graphLines = document.getElementById('graphLines');
  var fileLabel  = document.getElementById('analyzeFilename');
  var steps      = ['astep1','astep2','astep3','astep4','astep5'];
  var dots       = ['adot1','adot2','adot3','adot4','adot5'];

  // Set filename
  fileLabel.textContent = uploadedFileName;

  // Phase 1: Document card slides up
  setTimeout(function() {
    docCard.classList.add('visible');
    fileLabel.classList.add('visible');
  }, 100);

  // Phase 2: Text lines appear one by one
  docLines.forEach(function(line, i) {
    setTimeout(function() { line.classList.add('visible'); }, 400 + i * 60);
  });

  // Phase 3: Scan line starts sweeping
  setTimeout(function() {
    scanLine.classList.add('active');
    scanGlow.classList.add('active');
  }, 1200);

  // Phase 4: Graph nodes appear
  graphNodes.forEach(function(node, i) {
    setTimeout(function() {
      node.classList.add('visible');
      setTimeout(function() { node.classList.add('pulse'); }, 300);
    }, 1500 + i * 80);
  });

  // Phase 5: Graph connector lines fade in
  setTimeout(function() {
    graphLines.classList.add('visible');
  }, 2200);

  // Phase 6: Progress steps cycle
  var currentStep = 0;
  function advanceStep() {
    if (currentStep > 0) {
      document.getElementById(steps[currentStep - 1]).classList.remove('active');
      document.getElementById(steps[currentStep - 1]).classList.add('done');
      document.getElementById(dots[currentStep - 1]).classList.remove('active');
      document.getElementById(dots[currentStep - 1]).classList.add('done');
    }
    if (currentStep < steps.length) {
      document.getElementById(steps[currentStep]).classList.add('active');
      document.getElementById(dots[currentStep]).classList.add('active');
      currentStep++;
      setTimeout(advanceStep, 900);
    }
  }
  setTimeout(advanceStep, 600);
}

// ── Form Submit (async with animation) ───────────────

form.addEventListener('submit', function(e) {
  e.preventDefault(); // Stop the normal form POST

  var file = fileInput.files[0];
  if (!file) return;

  // Start the animation
  runAnalyzeAnimation(file.name);

  // Submit form data via fetch in the background
  var formData = new FormData(form);

  var fetchDone = fetch(form.action, {
    method: 'POST',
    body: formData,
    redirect: 'follow'
  });

  // Minimum animation time: 5 seconds
  var minTime = new Promise(function(resolve) {
    setTimeout(resolve, 5000);
  });

  // Wait for BOTH the server response AND the animation to finish
  Promise.all([fetchDone, minTime]).then(function(results) {
    var response = results[0];
    // Redirect to wherever the server sent us (dashboard or back to index on error)
    window.location.href = response.url;
  }).catch(function() {
    // If fetch fails, just submit normally
    form.submit();
  });
});

// ── Flash auto-dismiss ───────────────────────────────

setTimeout(function() {
  document.querySelectorAll('.flash').forEach(function(el) {
    el.style.transition = 'opacity 0.3s';
    el.style.opacity = '0';
    setTimeout(function() { el.remove(); }, 300);
  });
}, 5000);
