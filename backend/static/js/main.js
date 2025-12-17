// AI Speech Feedback App - Main JavaScript

class SpeechAnalysisApp {
    constructor() {
        this.initializeElements();
        this.setupEventListeners();
        this.progressInterval = null;
        this.isProcessing = false;
    }

    initializeElements() {
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('videoFile');
        this.fileInfo = document.getElementById('fileInfo');
        this.fileName = document.getElementById('fileName');
        this.fileSize = document.getElementById('fileSize');
        this.submitBtn = document.getElementById('submitBtn');
        this.progressSection = document.getElementById('progressSection');
        this.uploadForm = document.getElementById('uploadForm');
        this.errorMessage = document.getElementById('errorMessage');
        this.successMessage = document.getElementById('successMessage');
        this.analysisMode = document.getElementById('analysisMode');
        this.fullAnalysisCard = document.getElementById('fullAnalysis');
        this.vocalAnalysisCard = document.getElementById('vocalAnalysis');
    }

    setupEventListeners() {
        // Upload area interactions
        this.uploadArea.addEventListener('click', () => this.fileInput.click());
        this.uploadArea.addEventListener('dragover', (e) => this.handleDragOver(e));
        this.uploadArea.addEventListener('dragleave', () => this.handleDragLeave());
        this.uploadArea.addEventListener('drop', (e) => this.handleDrop(e));

        // File input change
        this.fileInput.addEventListener('change', (e) => this.handleFileSelect(e.target.files[0]));

        // Form submission
        this.uploadForm.addEventListener('submit', (e) => this.handleFormSubmit(e));

        // Analysis mode selection
        this.fullAnalysisCard.addEventListener('click', () => this.selectAnalysisMode('full'));
        this.vocalAnalysisCard.addEventListener('click', () => this.selectAnalysisMode('vocal'));

        // Keyboard accessibility
        this.uploadArea.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                this.fileInput.click();
            }
        });

        // Analysis mode keyboard accessibility
        [this.fullAnalysisCard, this.vocalAnalysisCard].forEach(card => {
            card.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    card.click();
                }
            });
        });

        // Prevent default drag behaviors globally
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            document.addEventListener(eventName, this.preventDefaults, false);
        });
    }

    preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    handleDragOver(e) {
        e.preventDefault();
        this.uploadArea.classList.add('dragover');
    }

    handleDragLeave() {
        this.uploadArea.classList.remove('dragover');
    }

    handleDrop(e) {
        e.preventDefault();
        this.uploadArea.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            this.handleFileSelect(files[0]);
        }
    }

    handleFileSelect(file) {
        if (!file) return;

        // Validate file type
        const allowedTypes = ['video/mp4', 'video/mov', 'video/avi', 'video/x-msvideo', 'video/quicktime'];
        if (!allowedTypes.includes(file.type) && !this.isValidVideoExtension(file.name)) {
            this.showError('Please select a valid video file (MP4, MOV, AVI, MKV)');
            return;
        }

        // No file size restrictions - users can upload any size video

        // Update UI
        this.fileName.textContent = `📹 ${file.name}`;
        this.fileSize.textContent = `Size: ${this.formatFileSize(file.size)}`;
        this.fileInfo.style.display = 'block';
        
        // Update upload area appearance
        this.uploadArea.classList.add('has-file');
        this.uploadArea.querySelector('.upload-text').textContent = 'Video selected! Ready to analyze';
        this.uploadArea.querySelector('.upload-icon').textContent = '✅';
        
        // Enable submit button
        this.submitBtn.disabled = false;
        
        // Hide any previous errors
        this.hideError();
        
        // Show success message
        this.showSuccess(`Video file selected successfully! (${this.formatFileSize(file.size)})`);

        // Set file to input
        const dt = new DataTransfer();
        dt.items.add(file);
        this.fileInput.files = dt.files;
    }

    isValidVideoExtension(filename) {
        const validExtensions = ['.mp4', '.mov', '.avi', '.mkv'];
        const extension = filename.toLowerCase().substring(filename.lastIndexOf('.'));
        return validExtensions.includes(extension);
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    showError(message) {
        if (this.errorMessage) {
            this.errorMessage.textContent = message;
            this.errorMessage.style.display = 'block';
            setTimeout(() => this.hideError(), 5000);
        }
    }

    hideError() {
        if (this.errorMessage) {
            this.errorMessage.style.display = 'none';
        }
    }

    showSuccess(message) {
        if (this.successMessage) {
            this.successMessage.textContent = message;
            this.successMessage.style.display = 'block';
            setTimeout(() => this.hideSuccess(), 3000);
        }
    }

    hideSuccess() {
        if (this.successMessage) {
            this.successMessage.style.display = 'none';
        }
    }

    handleFormSubmit(e) {
        if (this.isProcessing) {
            e.preventDefault();
            return;
        }

        // Validate file selection
        if (!this.fileInput.files || this.fileInput.files.length === 0) {
            e.preventDefault();
            this.showError('Please select a video file first');
            return;
        }

        this.debugLog('Form submitted, starting progress tracking');
        
        this.isProcessing = true;
        this.submitBtn.disabled = true;
        this.submitBtn.innerHTML = '<span class="spinner"></span>Processing...';

        // Show progress section immediately
        this.progressSection.style.display = 'block';
        this.progressSection.scrollIntoView({ behavior: 'smooth' });
        
        // Start with initial progress
        this.updateProgressDisplay(5, '🚀 Starting AI analysis...');

        // Start polling for progress updates
        this.startProgressPolling();
    }

    startProgressPolling() {
        this.progressInterval = setInterval(() => {
            fetch('/progress')
                .then(response => response.json())
                .then(data => {
                    this.debugLog(`Progress received: ${data.progress}% - ${data.message}`);
                    this.updateProgressDisplay(data.progress, data.message);

                    if (data.status === 'completed' || data.status === 'error') {
                        clearInterval(this.progressInterval);
                        if (data.status === 'completed') {
                            this.updateProgressDisplay(100, '✅ Analysis complete! Redirecting...');
                        } else {
                            this.handleProgressError(data.message);
                        }
                    }
                })
                .catch(error => {
                    this.debugLog('Progress polling error: ' + error);
                    this.handleProgressError('Connection error occurred');
                });
        }, 500); // Poll every 500ms for smoother updates
    }

    updateProgressDisplay(progress, message) {
        this.debugLog(`Updating display: ${progress}% - ${message}`);
        
        // Update progress percentage
        const progressPercentage = document.getElementById('progressPercentage');
        if (progressPercentage) {
            progressPercentage.textContent = progress + '%';
        }
        
        // Update progress bar
        const progressFill = document.getElementById('progressFill');
        if (progressFill) {
            progressFill.style.width = progress + '%';
        }
        
        // Update progress circle
        const progressCircle = document.getElementById('progressCircle');
        if (progressCircle) {
            progressCircle.style.setProperty('--progress', progress);
        }
        
        // Update text
        const progressSubtext = document.getElementById('progressSubtext');
        if (progressSubtext) {
            progressSubtext.textContent = message;
        }
        
        // Update steps
        this.updateStepsBasedOnProgress(progress);

        // Add bounce animation for significant progress updates
        if (progress % 20 === 0 && progress > 0) {
            progressCircle?.classList.add('progress-bounce');
            setTimeout(() => progressCircle?.classList.remove('progress-bounce'), 600);
        }
    }

    updateStepsBasedOnProgress(progress) {
        // Reset all steps
        for (let i = 1; i <= 5; i++) {
            const step = document.getElementById(`step${i}`);
            if (step) {
                step.classList.remove('active', 'completed');
            }
        }

        // Activate current step and mark completed ones
        if (progress >= 5) {
            const step1 = document.getElementById('step1');
            if (step1) {
                if (progress >= 35) {
                    step1.classList.add('completed');
                } else {
                    step1.classList.add('active');
                }
            }
        }
        
        if (progress >= 35) {
            const step2 = document.getElementById('step2');
            if (step2) {
                if (progress >= 50) {
                    step2.classList.add('completed');
                } else {
                    step2.classList.add('active');
                }
            }
        }
        
        if (progress >= 50) {
            const step3 = document.getElementById('step3');
            if (step3) {
                if (progress >= 70) {
                    step3.classList.add('completed');
                } else {
                    step3.classList.add('active');
                }
            }
        }
        
        if (progress >= 70) {
            const step4 = document.getElementById('step4');
            if (step4) {
                if (progress >= 85) {
                    step4.classList.add('completed');
                } else {
                    step4.classList.add('active');
                }
            }
        }
        
        if (progress >= 85) {
            const step5 = document.getElementById('step5');
            if (step5) {
                if (progress >= 100) {
                    step5.classList.add('completed');
                } else {
                    step5.classList.add('active');
                }
            }
        }
    }

    handleProgressError(message) {
        this.isProcessing = false;
        this.submitBtn.disabled = false;
        this.submitBtn.textContent = '🚀 Start AI Analysis';
        
        const progressSection = document.getElementById('progressSection');
        if (progressSection) {
            progressSection.innerHTML = `
                <div class="progress-error">
                    <div class="error-icon">❌</div>
                    <h3>Analysis Failed</h3>
                    <p>${message}</p>
                    <button onclick="location.reload()" class="upload-btn" style="margin-top: 15px;">
                        Try Again
                    </button>
                </div>
            `;
        }
    }

    debugLog(message) {
        console.log('[Speech Analysis App]:', message);
    }

    // Utility method to estimate processing time
    estimateProcessingTime(fileSize) {
        // Rough estimation: 1MB = 2 seconds processing time
        const estimatedSeconds = Math.ceil(fileSize / (1024 * 1024)) * 2;
        return Math.max(30, Math.min(estimatedSeconds, 300)); // Between 30s and 5min
    }

    // Method to add file actions
    addFileActions() {
        const fileActions = document.createElement('div');
        fileActions.className = 'file-actions';
        fileActions.innerHTML = `
            <button type="button" class="file-action-btn" onclick="app.removeFile()">
                🗑️ Remove
            </button>
            <button type="button" class="file-action-btn" onclick="app.fileInput.click()">
                🔄 Change
            </button>
        `;
        this.fileInfo.appendChild(fileActions);
    }

    removeFile() {
        this.fileInput.value = '';
        this.fileInfo.style.display = 'none';
        this.uploadArea.classList.remove('has-file');
        this.uploadArea.querySelector('.upload-text').textContent = 'Drop your video here or click to browse';
        this.uploadArea.querySelector('.upload-icon').textContent = '📹';
        this.submitBtn.disabled = true;
        this.hideSuccess();
    }

    selectAnalysisMode(mode) {
        // Remove active class from both cards
        this.fullAnalysisCard.classList.remove('active');
        this.vocalAnalysisCard.classList.remove('active');
        
        // Add active class to selected card
        if (mode === 'full') {
            this.fullAnalysisCard.classList.add('active');
            this.analysisMode.value = 'full';
            this.updateProgressStepsForMode('full');
        } else {
            this.vocalAnalysisCard.classList.add('active');
            this.analysisMode.value = 'vocal';
            this.updateProgressStepsForMode('vocal');
        }
        
        this.debugLog(`Analysis mode selected: ${mode}`);
    }

    updateProgressStepsForMode(mode) {
        const step4 = document.getElementById('step4');
        const step4Text = document.getElementById('step4Text');
        
        if (mode === 'vocal') {
            // Change body language step to tone analysis for vocal mode
            if (step4Text) {
                step4Text.textContent = 'Tone Analysis';
            }
            if (step4) {
                step4.querySelector('span[aria-hidden="true"]').textContent = '🎵';
            }
        } else {
            // Reset to body language for full mode
            if (step4Text) {
                step4Text.textContent = 'Body Language';
            }
            if (step4) {
                step4.querySelector('span[aria-hidden="true"]').textContent = '🎭';
            }
        }
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.app = new SpeechAnalysisApp();
    
    // Add accessibility improvements
    document.body.insertAdjacentHTML('afterbegin', `
        <a href="#main-content" class="skip-link">Skip to main content</a>
    `);
    
    // Add main content ID for accessibility
    const mainContainer = document.querySelector('.main-container');
    if (mainContainer) {
        mainContainer.id = 'main-content';
        mainContainer.setAttribute('role', 'main');
    }
    
    // Add ARIA labels
    const uploadArea = document.getElementById('uploadArea');
    if (uploadArea) {
        uploadArea.setAttribute('role', 'button');
        uploadArea.setAttribute('aria-label', 'Click to select video file or drag and drop');
        uploadArea.setAttribute('tabindex', '0');
    }
    
    console.log('🎤 AI Speech Feedback App initialized successfully!');
});

// Export for potential module use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SpeechAnalysisApp;
}