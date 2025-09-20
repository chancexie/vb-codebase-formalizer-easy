document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const ollamaUrlInput = document.getElementById('ollama-url');
    const modelNameInput = document.getElementById('model-name');
    const temperatureInput = document.getElementById('temperature');
    const numCtxInput = document.getElementById('num-ctx');
    const maxCharsInput = document.getElementById('max-chars');
    const promptPathInput = document.getElementById('prompt-path');
    const testConnectionBtn = document.getElementById('test-connection');
    const saveConfigBtn = document.getElementById('save-config');
    const resetConfigBtn = document.getElementById('reset-config');
    const connectionStatus = document.getElementById('connection-status');
    const folderInput = document.getElementById('folder-input');
    const dropArea = document.getElementById('drop-area');
    const folderStats = document.getElementById('folder-stats');
    const startBtn = document.getElementById('start-btn');
    const cancelBtn = document.getElementById('cancel-btn');
    const downloadBtn = document.getElementById('download-btn');
    const clearResultsBtn = document.getElementById('clear-results');
    const processedCount = document.getElementById('processed-count');
    const totalCount = document.getElementById('total-count');
    const successCount = document.getElementById('success-count');
    const failedCount = document.getElementById('failed-count');
    const skippedCount = document.getElementById('skipped-count');
    const throughputSpan = document.getElementById('throughput');
    const etaSpan = document.getElementById('eta');
    const elapsedSpan = document.getElementById('elapsed');
    const progressFill = document.getElementById('progress-fill');
    const progressPercent = document.getElementById('progress-percent');
    const fileList = document.getElementById('file-list');
    const toggleLogsBtn = document.getElementById('toggle-logs');
    const clearLogsBtn = document.getElementById('clear-logs');
    const exportLogsBtn = document.getElementById('export-logs');
    const downloadReportBtn = document.getElementById('download-run-report');
    const logs = document.getElementById('logs');
    const logContent = document.getElementById('log-content');

    // App state
    let currentJobId = null;
    let selectedFiles = [];
    let progressInterval = null;
    let vbFilesCount = 0;
    let totalFilesCount = 0;
    let jobStartTime = null;
    let isJobRunning = false;

    // Load initial configuration
    loadConfig();

    // Event listeners
    testConnectionBtn.addEventListener('click', testConnection);
    saveConfigBtn.addEventListener('click', saveConfig);
    resetConfigBtn.addEventListener('click', resetConfig);
    folderInput.addEventListener('change', handleFolderSelect);
    startBtn.addEventListener('click', startFormalization);
    cancelBtn.addEventListener('click', cancelJob);
    downloadBtn.addEventListener('click', downloadResults);
    clearResultsBtn.addEventListener('click', clearResults);
    toggleLogsBtn.addEventListener('click', () => {
        logs.classList.toggle('hidden');
    });
    clearLogsBtn.addEventListener('click', clearLogs);
    exportLogsBtn.addEventListener('click', exportLogs);
    downloadReportBtn.addEventListener('click', downloadRunReport);

    // Drag and drop functionality
    dropArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropArea.classList.add('highlight');
    });

    dropArea.addEventListener('dragleave', () => {
        dropArea.classList.remove('highlight');
    });

    dropArea.addEventListener('drop', (e) => {
        e.preventDefault();
        dropArea.classList.remove('highlight');
        
        // Handle folder drop
        if (e.dataTransfer.items) {
            for (let i = 0; i < e.dataTransfer.items.length; i++) {
                if (e.dataTransfer.items[i].kind === 'file') {
                    const entry = e.dataTransfer.items[i].webkitGetAsEntry();
                    if (entry && entry.isDirectory) {
                        // Simulate folder input change
                        folderInput.files = e.dataTransfer.files;
                        handleFolderSelect();
                        break;
                    }
                }
            }
        }
    });

    // Functions
    async function loadConfig() {
        try {
            const response = await fetch('/api/config');
            const config = await response.json();
            
            ollamaUrlInput.value = config.ollama_url || 'http://localhost:11434';
            modelNameInput.value = config.model || 'qwen2.5-coder:3b';
            temperatureInput.value = config.temperature || 0.1;
            numCtxInput.value = config.num_ctx || 4096;
            maxCharsInput.value = config.max_chars || 400000;
            promptPathInput.value = config.prompt_path || 'prompt.txt';
            
            log('Configuration loaded');
        } catch (error) {
            log('Error loading configuration: ' + error.message, true);
        }
    }

    async function saveConfig() {
        try {
            const config = {
                ollama_url: ollamaUrlInput.value,
                model: modelNameInput.value,
                temperature: parseFloat(temperatureInput.value),
                num_ctx: parseInt(numCtxInput.value),
                max_chars: parseInt(maxCharsInput.value),
                prompt_path: promptPathInput.value
            };
            
            const response = await fetch('/api/config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(config)
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                log('Configuration saved successfully');
            } else {
                log('Error saving configuration: ' + result.message, true);
            }
        } catch (error) {
            log('Error saving configuration: ' + error.message, true);
        }
    }

    async function testConnection() {
        connectionStatus.innerHTML = 'Testing connection...';
        connectionStatus.className = '';
        
        try {
            const response = await fetch(`/api/ping?url=${encodeURIComponent(ollamaUrlInput.value)}`);
            const result = await response.json();
            
            if (result.status === 'success') {
                connectionStatus.innerHTML = 'Connection successful! Ollama version: ' + 
                    (result.version ? JSON.stringify(result.version) : 'Unknown');
                connectionStatus.className = 'success';
            } else {
                connectionStatus.innerHTML = 'Connection failed: ' + result.message;
                connectionStatus.className = 'error';
            }
        } catch (error) {
            connectionStatus.innerHTML = 'Connection error: ' + error.message;
            connectionStatus.className = 'error';
        }
    }

    async function resetConfig() {
        try {
            ollamaUrlInput.value = 'http://localhost:11434';
            modelNameInput.value = 'qwen2.5-coder:3b';
            temperatureInput.value = 0.1;
            numCtxInput.value = 4096;
            maxCharsInput.value = 400000;
            promptPathInput.value = 'prompt.txt';
            
            log('Configuration reset to defaults');
        } catch (error) {
            log('Error resetting configuration: ' + error.message, true);
        }
    }

    function handleFolderSelect() {
        if (!folderInput.files || folderInput.files.length === 0) return;
        
        selectedFiles = Array.from(folderInput.files);
        vbFilesCount = selectedFiles.filter(file => file.name.toLowerCase().endsWith('.vb')).length;
        totalFilesCount = selectedFiles.length;
        
        folderStats.innerHTML = `
            <p>Selected folder: ${folderInput.files[0].webkitRelativePath.split('/')[0]}</p>
            <p>Total files: ${totalFilesCount}</p>
            <p>VB files to process: ${vbFilesCount}</p>
        `;
        
        startBtn.disabled = vbFilesCount === 0;
        log(`Folder selected with ${vbFilesCount} VB files`);
    }

    async function startFormalization() {
        if (vbFilesCount === 0) return;
        
        // Reset UI
        fileList.innerHTML = '';
        processedCount.textContent = '0';
        totalCount.textContent = vbFilesCount.toString();
        successCount.textContent = '0';
        failedCount.textContent = '0';
        skippedCount.textContent = '0';
        throughputSpan.textContent = '0';
        etaSpan.textContent = '--';
        elapsedSpan.textContent = '00:00';
        progressFill.style.width = '0%';
        progressPercent.textContent = '0%';
        startBtn.disabled = true;
        cancelBtn.disabled = false;
        downloadBtn.disabled = true;
        clearResultsBtn.disabled = true;
        exportLogsBtn.disabled = false;
        isJobRunning = true;
        jobStartTime = new Date();
        
        // Create form data with files
        const formData = new FormData();
        selectedFiles.filter(file => file.name.toLowerCase().endsWith('.vb')).forEach(file => {
            formData.append('files', file, file.webkitRelativePath);
        });
        
        try {
            const response = await fetch('/api/start', {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (result.job_id) {
                currentJobId = result.job_id;
                log(`Job started with ID: ${currentJobId}`);
                
                // Start progress polling
                progressInterval = setInterval(checkProgress, 1000);
            } else {
                log('Error starting job: ' + JSON.stringify(result), true);
                startBtn.disabled = false;
            }
        } catch (error) {
            log('Error starting formalization: ' + error.message, true);
            startBtn.disabled = false;
        }
    }

    async function checkProgress() {
        if (!currentJobId) return;
        
        try {
            const response = await fetch(`/api/progress?job_id=${currentJobId}`);
            const status = await response.json();
            
            updateProgressUI(status);
            
            if (status.status !== 'running') {
                clearInterval(progressInterval);
                startBtn.disabled = false;
                cancelBtn.disabled = true;
                downloadBtn.disabled = false;
                clearResultsBtn.disabled = false;
                downloadReportBtn.disabled = false;
                isJobRunning = false;
                
                if (status.status === 'completed') {
                    log('Formalization completed successfully');
                } else {
                    log('Formalization completed with errors', true);
                }
            }
        } catch (error) {
            log('Error checking progress: ' + error.message, true);
        }
    }

    function updateProgressUI(status) {
        processedCount.textContent = status.files_processed.toString();
        totalCount.textContent = status.files_total.toString();
        successCount.textContent = status.files_success.toString();
        failedCount.textContent = status.files_failed.toString();
        skippedCount.textContent = status.files_skipped.toString();
        
        const progressPercentValue = status.files_total > 0 
            ? Math.round((status.files_processed / status.files_total) * 100) 
            : 0;
        progressFill.style.width = `${progressPercentValue}%`;
        progressPercent.textContent = `${progressPercentValue}%`;
        
        // Calculate throughput and ETA
        if (jobStartTime && isJobRunning) {
            const elapsedMs = new Date() - jobStartTime;
            const elapsedMinutes = elapsedMs / 60000;
            const elapsedSeconds = Math.floor(elapsedMs / 1000);
            
            // Update elapsed time
            const minutes = Math.floor(elapsedSeconds / 60);
            const seconds = elapsedSeconds % 60;
            elapsedSpan.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            
            // Calculate throughput
            const throughput = elapsedMinutes > 0 ? Math.round(status.files_processed / elapsedMinutes) : 0;
            throughputSpan.textContent = throughput.toString();
            
            // Calculate ETA
            const remainingFiles = status.files_total - status.files_processed;
            if (throughput > 0 && remainingFiles > 0) {
                const etaMinutes = Math.round(remainingFiles / throughput);
                etaSpan.textContent = etaMinutes > 60 
                    ? `${Math.floor(etaMinutes / 60)}h ${etaMinutes % 60}m`
                    : `${etaMinutes}m`;
            } else {
                etaSpan.textContent = '--';
            }
        }
        
        // Update file list
        fileList.innerHTML = '';
        status.tasks.forEach(task => {
            const fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            
            const fileName = document.createElement('span');
            fileName.textContent = task.rel_path;
            
            const statusBadge = document.createElement('span');
            statusBadge.className = `file-status status-${task.status}`;
            statusBadge.textContent = task.status;
            
            fileItem.appendChild(fileName);
            fileItem.appendChild(statusBadge);
            fileList.appendChild(fileItem);
            
            if (task.error) {
                const errorMsg = document.createElement('div');
                errorMsg.className = 'error-message';
                errorMsg.textContent = task.error;
                fileItem.appendChild(errorMsg);
            }
        });
    }

    async function downloadResults() {
        if (!currentJobId) return;
        
        try {
            window.location.href = `/api/download?job_id=${currentJobId}`;
            log('Downloading results...');
        } catch (error) {
            log('Error downloading results: ' + error.message, true);
        }
    }

    async function cancelJob() {
        if (!currentJobId) return;
        
        try {
            // For now, just stop polling - in a full implementation, you'd call a cancel endpoint
            clearInterval(progressInterval);
            isJobRunning = false;
            startBtn.disabled = false;
            cancelBtn.disabled = true;
            log('Job cancelled by user', true);
        } catch (error) {
            log('Error cancelling job: ' + error.message, true);
        }
    }

    async function clearResults() {
        if (!currentJobId) return;
        
        try {
            // Reset UI
            fileList.innerHTML = '';
            processedCount.textContent = '0';
            totalCount.textContent = '0';
            successCount.textContent = '0';
            failedCount.textContent = '0';
            skippedCount.textContent = '0';
            throughputSpan.textContent = '0';
            etaSpan.textContent = '--';
            elapsedSpan.textContent = '00:00';
            progressFill.style.width = '0%';
            progressPercent.textContent = '0%';
            
            currentJobId = null;
            clearResultsBtn.disabled = true;
            downloadBtn.disabled = true;
            downloadReportBtn.disabled = true;
            
            log('Results cleared');
        } catch (error) {
            log('Error clearing results: ' + error.message, true);
        }
    }

    function clearLogs() {
        logContent.innerHTML = '';
        log('Logs cleared');
    }

    function exportLogs() {
        const logText = logContent.textContent;
        const blob = new Blob([logText], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `vb-formalizer-logs-${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        log('Logs exported');
    }

    async function downloadRunReport() {
        if (!currentJobId) return;
        
        try {
            window.location.href = `/api/report?job_id=${currentJobId}`;
            log('Downloading run report...');
        } catch (error) {
            log('Error downloading run report: ' + error.message, true);
        }
    }

    function log(message, isError = false) {
        const timestamp = new Date().toLocaleTimeString();
        const logEntry = `[${timestamp}] ${message}`;
        
        logContent.innerHTML += isError 
            ? `<div class="log-error">${logEntry}</div>` 
            : `<div>${logEntry}</div>`;
        
        logs.scrollTop = logs.scrollHeight;
    }
});
