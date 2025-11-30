// API Base URL
const API_BASE = '/api';

// State
let currentTaskId = null;
let pollInterval = null;

// DOM Elements
const uploadArea = document.getElementById('upload-area');
const fileInput = document.getElementById('file-input');
const uploadSection = document.getElementById('upload-section');
const fileSelected = document.getElementById('file-selected');
const processingSection = document.getElementById('processing-section');
const resultSection = document.getElementById('result-section');
const errorSection = document.getElementById('error-section');

const selectedFilename = document.getElementById('selected-filename');
const selectedFilesize = document.getElementById('selected-filesize');
const processBtn = document.getElementById('process-btn');
const downloadBtn = document.getElementById('download-btn');
const newVideoBtn = document.getElementById('new-video-btn');
const retryBtn = document.getElementById('retry-btn');

const processingMessage = document.getElementById('processing-message');
const progressFill = document.getElementById('progress-fill');
const progressText = document.getElementById('progress-text');
const errorMessage = document.getElementById('error-message');

// Drag and drop handlers
uploadArea.addEventListener('click', () => fileInput.click());
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect(files[0]);
    }
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileSelect(e.target.files[0]);
    }
});

// File selection handler
function handleFileSelect(file) {
    // Validate file type
    const validTypes = ['video/mp4', 'video/avi', 'video/quicktime', 'video/x-matroska', 'video/x-flv', 'video/x-ms-wmv'];
    if (!validTypes.includes(file.type) && !file.name.match(/\.(mp4|avi|mov|mkv|flv|wmv)$/i)) {
        showError('Invalid file type. Please upload a video file.');
        return;
    }

    // Validate file size (100MB)
    const maxSize = 100 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('File too large. Maximum size is 100MB.');
        return;
    }

    // Display file info
    selectedFilename.textContent = file.name;
    selectedFilesize.textContent = formatFileSize(file.size);

    // Show file selected section
    uploadArea.style.display = 'none';
    fileSelected.style.display = 'flex';

    // Store file for upload
    fileInput.dataset.file = file.name;
}

// Process button handler
processBtn.addEventListener('click', async () => {
    const file = fileInput.files[0];
    if (!file) return;

    try {
        // Upload file
        showProcessing('Uploading video...');
        const uploadResponse = await uploadFile(file);
        currentTaskId = uploadResponse.task_id;

        // Start processing
        updateProgress(5, 'Starting processing...');
        await startProcessing(currentTaskId);

        // Poll for status
        startPolling();

    } catch (error) {
        showError(error.message || 'Upload failed');
    }
});

// Upload file
async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE}/upload`, {
        method: 'POST',
        body: formData
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Upload failed');
    }

    return await response.json();
}

// Start processing
async function startProcessing(taskId) {
    const response = await fetch(`${API_BASE}/process/${taskId}`, {
        method: 'POST'
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Processing failed to start');
    }

    return await response.json();
}

// Poll for status
function startPolling() {
    pollInterval = setInterval(async () => {
        try {
            const status = await getStatus(currentTaskId);
            updateProgress(status.progress, status.message);

            // Update steps
            if (status.progress >= 10) {
                document.getElementById('step-1').classList.add('active');
            }
            if (status.progress >= 30) {
                document.getElementById('step-2').classList.add('active');
            }
            if (status.progress >= 90) {
                document.getElementById('step-3').classList.add('active');
            }

            // Check if completed
            if (status.status === 'completed') {
                stopPolling();
                showResult();
            } else if (status.status === 'failed') {
                stopPolling();
                showError(status.message);
            }

        } catch (error) {
            stopPolling();
            showError('Failed to get status');
        }
    }, 2000); // Poll every 2 seconds
}

// Get status
async function getStatus(taskId) {
    const response = await fetch(`${API_BASE}/status/${taskId}`);

    if (!response.ok) {
        throw new Error('Failed to get status');
    }

    return await response.json();
}

// Stop polling
function stopPolling() {
    if (pollInterval) {
        clearInterval(pollInterval);
        pollInterval = null;
    }
}

// Download result
downloadBtn.addEventListener('click', () => {
    if (currentTaskId) {
        window.location.href = `${API_BASE}/download/${currentTaskId}`;
    }
});

// New video button
newVideoBtn.addEventListener('click', reset);
retryBtn.addEventListener('click', reset);

// UI Functions
function showProcessing(message) {
    uploadSection.style.display = 'none';
    processingSection.style.display = 'block';
    resultSection.style.display = 'none';
    errorSection.style.display = 'none';

    processingMessage.textContent = message;
    updateProgress(0, message);
}

function showResult() {
    uploadSection.style.display = 'none';
    processingSection.style.display = 'none';
    resultSection.style.display = 'block';
    errorSection.style.display = 'none';
}

function showError(message) {
    uploadSection.style.display = 'none';
    processingSection.style.display = 'none';
    resultSection.style.display = 'none';
    errorSection.style.display = 'block';

    errorMessage.textContent = message;
}

function updateProgress(percent, message) {
    progressFill.style.width = `${percent}%`;
    progressText.textContent = `${Math.round(percent)}%`;
    processingMessage.textContent = message;
}

function reset() {
    // Reset state
    currentTaskId = null;
    stopPolling();

    // Reset UI
    uploadSection.style.display = 'block';
    processingSection.style.display = 'none';
    resultSection.style.display = 'none';
    errorSection.style.display = 'none';

    uploadArea.style.display = 'block';
    fileSelected.style.display = 'none';

    // Reset form
    fileInput.value = '';

    // Reset steps
    document.querySelectorAll('.step').forEach(step => {
        step.classList.remove('active');
    });
}

// Helper functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}
