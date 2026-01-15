// ============================================
// AUDIOBOOK CONVERTER - MAIN JAVASCRIPT
// ============================================

// Utility Functions
function getElement(id) {
    return document.getElementById(id);
}

function showToast(message, type) {
    const toast = getElement('toast');
    const toastIcon = getElement('toastIcon');
    const toastMessage = getElement('toastMessage');
    
    const icons = {
        success: '✅',
        error: '❌',
        warning: '⚠️',
        info: 'ℹ️'
    };
    
    toastIcon.textContent = icons[type] || icons.info;
    toastMessage.textContent = message;
    toast.className = 'toast ' + type + ' show';
    
    setTimeout(function() {
        toast.classList.remove('show');
    }, 4000);
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 B';
    var k = 1024;
    var sizes = ['B', 'KB', 'MB', 'GB'];
    var i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
}

// ============================================
// FOLDER PRESETS
// ============================================
function setPresetFolder(preset) {
    const username = 'User'; // Will be replaced by actual username from server
    const folderInput = getElement('outputFolder');
    
    const presets = {
        'desktop': `C:\\Users\\${username}\\Desktop\\Audiobooks`,
        'documents': `C:\\Users\\${username}\\Documents\\Audiobooks`,
        'music': `C:\\Users\\${username}\\Music\\Audiobooks`,
        'downloads': `C:\\Users\\${username}\\Downloads\\Audiobooks`
    };
    
    if (presets[preset]) {
        folderInput.value = presets[preset];
        showToast('Đã chọn: ' + preset, 'info');
    }
}

// ============================================
// TAB SWITCHING
// ============================================
function switchTab(tabName) {
    var tabEbook = getElement('tabEbook');
    var tabYoutube = getElement('tabYoutube');
    
    tabEbook.classList.remove('active');
    tabYoutube.classList.remove('active');
    
    if (tabName === 'ebook') {
        tabEbook.classList.add('active');
    } else {
        tabYoutube.classList.add('active');
    }
    
    var panelEbook = getElement('panelEbook');
    var panelYoutube = getElement('panelYoutube');
    
    panelEbook.classList.remove('active');
    panelYoutube.classList.remove('active');
    
    if (tabName === 'ebook') {
        panelEbook.classList.add('active');
    } else {
        panelYoutube.classList.add('active');
    }
}

// ============================================
// FILE UPLOAD
// ============================================
var selectedFile = null;

function initDropzone() {
    var dropzone = getElement('dropzone');
    var fileInput = getElement('fileInput');
    
    dropzone.addEventListener('click', function() {
        fileInput.click();
    });
    
    dropzone.addEventListener('dragover', function(e) {
        e.preventDefault();
        dropzone.classList.add('dragover');
    });
    
    dropzone.addEventListener('dragleave', function() {
        dropzone.classList.remove('dragover');
    });
    
    dropzone.addEventListener('drop', function(e) {
        e.preventDefault();
        dropzone.classList.remove('dragover');
        
        var files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });
    
    fileInput.addEventListener('change', function(e) {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });
}

function handleFileSelect(file) {
    var ext = file.name.split('.').pop().toLowerCase();
    var allowedFormats = ['epub', 'pdf', 'txt', 'azw3'];
    
    if (allowedFormats.indexOf(ext) === -1) {
        showToast('Định dạng không hỗ trợ! Chọn: EPUB, PDF, TXT, AZW3', 'error');
        return;
    }
    
    if (file.size > 100 * 1024 * 1024) {
        showToast('File quá lớn! Tối đa 100MB', 'error');
        return;
    }
    
    selectedFile = file;
    
    getElement('fileName').textContent = file.name;
    getElement('fileSize').textContent = formatFileSize(file.size);
    getElement('dropzone').style.display = 'none';
    getElement('selectedFile').classList.add('show');
    getElement('btnConvert').disabled = false;
    
    showToast('Đã chọn: ' + file.name, 'success');
}

function initRemoveFile() {
    getElement('btnRemoveFile').addEventListener('click', function() {
        selectedFile = null;
        getElement('fileInput').value = '';
        getElement('dropzone').style.display = 'flex';
        getElement('selectedFile').classList.remove('show');
        getElement('btnConvert').disabled = true;
    });
}

// ============================================
// SPEED SLIDER
// ============================================
function initSpeedSlider() {
    var speedRange = getElement('speedRange');
    var speedValue = getElement('speedValue');
    
    speedRange.addEventListener('input', function() {
        speedValue.textContent = parseFloat(speedRange.value).toFixed(1) + 'x';
    });
}

// ============================================
// EBOOK CONVERSION
// ============================================
function initConvertButton() {
    getElement('btnConvert').addEventListener('click', function() {
        if (!selectedFile) {
            showToast('Vui lòng chọn file trước!', 'warning');
            return;
        }
        
        convertEbook();
    });
}

function convertEbook() {
    var formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('voice', getElement('voiceSelect').value);
    formData.append('speed', getElement('speedRange').value);
    
    // Get custom output folder
    var outputFolder = getElement('outputFolder').value.trim();
    if (outputFolder) {
        formData.append('output_folder', outputFolder);
    }
    
    getElement('btnConvert').disabled = true;
    getElement('cardProgress').classList.add('show');
    getElement('cardResults').classList.remove('show');
    updateProgress(5, 'Đang tải file lên...');
    
    var progress = 5;
    var progressInterval = setInterval(function() {
        if (progress < 85) {
            progress += Math.random() * 10;
            progress = Math.min(progress, 85);
            updateProgress(progress, 'Đang chuyển đổi...');
        }
    }, 1000);
    
    fetch('/convert', {
        method: 'POST',
        body: formData
    })
    .then(function(response) {
        return response.json();
    })
    .then(function(data) {
        clearInterval(progressInterval);
        
        if (data.success) {
            updateProgress(100, 'Hoàn thành!');
            showToast('Đã tạo ' + data.converted + '/' + data.total_chapters + ' file audio!', 'success');
            
            setTimeout(function() {
                getElement('cardProgress').classList.remove('show');
                showResults(data);
            }, 800);
        } else {
            getElement('cardProgress').classList.remove('show');
            showToast(data.error, 'error');
        }
    })
    .catch(function(error) {
        clearInterval(progressInterval);
        getElement('cardProgress').classList.remove('show');
        showToast('Lỗi kết nối: ' + error.message, 'error');
    })
    .finally(function() {
        getElement('btnConvert').disabled = false;
    });
}

function updateProgress(percent, status) {
    getElement('progressBar').style.width = percent + '%';
    getElement('progressPercent').textContent = Math.round(percent) + '%';
    getElement('progressStatus').textContent = status;
}

function showResults(data) {
    getElement('cardResults').classList.add('show');
    
    // Stats
    getElement('resultsStats').innerHTML = '📊 Đã chuyển đổi: <strong>' + data.converted + '</strong> / ' + data.total_chapters + ' chương';
    
    // Show output path if custom folder was used
    if (data.output_path) {
        getElement('outputPathInfo').innerHTML = 
            '<div class="output-path-box">' +
                '<span class="output-path-icon">📁</span>' +
                '<div class="output-path-text">' +
                    '<div class="output-path-label">Đã lưu tại:</div>' +
                    '<div class="output-path-value">' + data.output_path + '</div>' +
                '</div>' +
            '</div>';
        getElement('outputPathInfo').style.display = 'block';
    }
    
    // File list
    var listHtml = '';
    for (var i = 0; i < data.files.length; i++) {
        var file = data.files[i];
        listHtml += '<div class="result-item">' +
            '<div class="result-item-info">' +
                '<span class="result-item-icon">🎵</span>' +
                '<span class="result-item-name">' + file.title + '</span>' +
            '</div>' +
            '<div class="result-item-actions">' +
                '<button class="btn-action" onclick="playAudio(\'' + file.filename + '\')" title="Phát">▶️</button>' +
                '<button class="btn-action" onclick="downloadFile(\'' + file.filename + '\')" title="Tải">⬇️</button>' +
            '</div>' +
        '</div>';
    }
    getElement('resultsList').innerHTML = listHtml;
}

function initDownloadAll() {
    getElement('btnDownloadAll').addEventListener('click', function() {
        window.location.href = '/download-all';
        showToast('Đang tải file ZIP...', 'info');
    });
}

// ============================================
// YOUTUBE DOWNLOAD
// ============================================
function initYoutubeDownload() {
    getElement('btnYoutubeDownload').addEventListener('click', function() {
        var url = getElement('youtubeUrl').value.trim();
        
        if (!url) {
            showToast('Vui lòng nhập link YouTube!', 'warning');
            return;
        }
        
        downloadYoutube(url);
    });
}

function downloadYoutube(url) {
    var outputFolder = getElement('ytOutputFolder').value.trim();
    
    getElement('btnYoutubeDownload').disabled = true;
    getElement('ytCardProgress').classList.add('show');
    getElement('ytCardResults').classList.remove('show');
    updateYtProgress(10, 'Đang kết nối YouTube...');
    
    var progress = 10;
    var progressInterval = setInterval(function() {
        if (progress < 85) {
            progress += Math.random() * 15;
            progress = Math.min(progress, 85);
            
            var status = 'Đang xử lý...';
            if (progress < 30) {
                status = 'Đang lấy thông tin video...';
            } else if (progress < 60) {
                status = 'Đang tải xuống...';
            } else {
                status = 'Đang chuyển đổi sang MP3...';
            }
            
            updateYtProgress(progress, status);
        }
    }, 700);
    
    var requestData = { url: url };
    if (outputFolder) {
        requestData.output_folder = outputFolder;
    }
    
    fetch('/youtube', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(requestData)
    })
    .then(function(response) {
        return response.json();
    })
    .then(function(data) {
        clearInterval(progressInterval);
        
        if (data.success) {
            updateYtProgress(100, 'Hoàn thành!');
            showToast('Tải xuống thành công: ' + data.title, 'success');
            
            setTimeout(function() {
                getElement('ytCardProgress').classList.remove('show');
                showYtResults(data);
            }, 800);
        } else {
            getElement('ytCardProgress').classList.remove('show');
            showToast(data.error, 'error');
        }
    })
    .catch(function(error) {
        clearInterval(progressInterval);
        getElement('ytCardProgress').classList.remove('show');
        showToast('Lỗi: ' + error.message, 'error');
    })
    .finally(function() {
        getElement('btnYoutubeDownload').disabled = false;
    });
}

function updateYtProgress(percent, status) {
    getElement('ytProgressBar').style.width = percent + '%';
    getElement('ytProgressPercent').textContent = Math.round(percent) + '%';
    getElement('ytProgressStatus').textContent = status;
}

function showYtResults(data) {
    getElement('ytCardResults').classList.add('show');
    
    var sizeText = data.size ? ' (' + formatFileSize(data.size) + ')' : '';
    
    // Show output path if custom folder was used
    if (data.output_path) {
        getElement('ytOutputPathInfo').innerHTML = 
            '<div class="output-path-box">' +
                '<span class="output-path-icon">📁</span>' +
                '<div class="output-path-text">' +
                    '<div class="output-path-label">Đã lưu tại:</div>' +
                    '<div class="output-path-value">' + data.output_path + '</div>' +
                '</div>' +
            '</div>';
        getElement('ytOutputPathInfo').style.display = 'block';
    }
    
    getElement('ytResultsList').innerHTML = 
        '<div class="result-item">' +
            '<div class="result-item-info">' +
                '<span class="result-item-icon">🎵</span>' +
                '<span class="result-item-name">' + data.title + sizeText + '</span>' +
            '</div>' +
            '<div class="result-item-actions">' +
                '<button class="btn-action" onclick="playAudio(\'' + data.filename + '\')" title="Phát">▶️</button>' +
                '<button class="btn-action" onclick="downloadFile(\'' + data.filename + '\')" title="Tải">⬇️</button>' +
            '</div>' +
        '</div>';
}

// ============================================
// AUDIO PLAYER & DOWNLOAD
// ============================================
function playAudio(filename) {
    var audioPlayer = getElement('audioPlayer');
    var ytAudioPlayer = getElement('ytAudioPlayer');
    
    var html = '<audio controls autoplay><source src="/download/' + filename + '" type="audio/mpeg"></audio>';
    
    if (getElement('panelEbook').classList.contains('active')) {
        audioPlayer.innerHTML = html;
    } else {
        ytAudioPlayer.innerHTML = html;
    }
    
    showToast('Đang phát...', 'info');
}

function downloadFile(filename) {
    var a = document.createElement('a');
    a.href = '/download/' + filename;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    
    showToast('Đang tải xuống...', 'info');
}

// ============================================
// INITIALIZATION
// ============================================
document.addEventListener('DOMContentLoaded', function() {
    initDropzone();
    initRemoveFile();
    initSpeedSlider();
    initConvertButton();
    initDownloadAll();
    initYoutubeDownload();
});

window.switchTab = switchTab;
window.playAudio = playAudio;
window.downloadFile = downloadFile;
window.setPresetFolder = setPresetFolder;