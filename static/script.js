document.addEventListener('DOMContentLoaded', () => {
    const dropArea = document.getElementById('drop-area');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const uploadPlaceholder = document.getElementById('upload-placeholder');
    const previewContainer = document.getElementById('preview-container');
    const imagePreview = document.getElementById('image-preview');
    const removeBtn = document.getElementById('remove-btn');
    const analyzeBtn = document.getElementById('analyze-btn');
    const uploadForm = document.getElementById('upload-form');
    
    const mainContent = document.querySelector('.main-content');
    const resultSection = document.getElementById('result-section');
    const loader = document.getElementById('loader');
    const resultContent = document.getElementById('result-content');
    const resetBtn = document.getElementById('reset-btn');
    
    let selectedFile = null;

    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    // Highlight drop area
    ['dragenter', 'dragover'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => dropArea.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => dropArea.classList.remove('dragover'), false);
    });

    // Handle dropped files
    dropArea.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    });

    // Handle browse click
    browseBtn.addEventListener('click', () => {
        fileInput.click();
    });

    // Handle file input change
    fileInput.addEventListener('change', function() {
        handleFiles(this.files);
    });

    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            
            // Validate type
            if (!file.type.match('image.*')) {
                alert('Lütfen sadece resim dosyası seçin (JPG, PNG vb.)');
                return;
            }
            
            selectedFile = file;
            
            // Preview image
            const reader = new FileReader();
            reader.readAsDataURL(file);
            reader.onloadend = function() {
                imagePreview.src = reader.result;
                uploadPlaceholder.classList.add('hidden');
                previewContainer.classList.remove('hidden');
                analyzeBtn.classList.remove('hidden');
            }
        }
    }

    // Remove selected image
    removeBtn.addEventListener('click', () => {
        resetUploadState();
    });

    function resetUploadState() {
        selectedFile = null;
        fileInput.value = '';
        uploadPlaceholder.classList.remove('hidden');
        previewContainer.classList.add('hidden');
        analyzeBtn.classList.add('hidden');
        
        mainContent.classList.remove('has-result');
        resultSection.classList.add('hidden');
    }

    // Form Submit via AJAX
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        if (!selectedFile) return;

        // UI Changes for loading
        mainContent.classList.add('has-result');
        resultSection.classList.remove('hidden');
        loader.classList.remove('hidden');
        resultContent.classList.add('hidden');
        analyzeBtn.disabled = true;

        const formData = new FormData();
        formData.append('file', selectedFile);

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            
            // Artificial delay to show the nice animation :)
            setTimeout(() => {
                showResult(data);
            }, 1500);
            
        } catch (error) {
            console.error('Error:', error);
            alert('Yükleme sırasında bir hata oluştu.');
            resetUploadState();
            analyzeBtn.disabled = false;
        }
    });

    function showResult(data) {
        loader.classList.add('hidden');
        resultContent.classList.remove('hidden');
        analyzeBtn.disabled = false;

        if (data.error) {
            document.getElementById('result-class').textContent = "Hata Oluştu";
            document.getElementById('result-class').style.color = "var(--danger-color)";
            document.getElementById('confidence-text').textContent = "---";
            document.getElementById('confidence-bar').style.width = "0%";
            document.getElementById('status-indicator').innerHTML = `<i class="fa-solid fa-circle-exclamation"></i> ${data.error}`;
            document.getElementById('status-indicator').className = "status-indicator disease";
            return;
        }

        // Fill data
        const className = data.class;
        const confidence = data.confidence;
        
        const isHealthy = className.toLowerCase().includes('healthy');
        
        document.getElementById('result-class').textContent = className;
        document.getElementById('result-class').style.color = ""; // reset color
        document.getElementById('confidence-text').textContent = `${confidence}%`;
        
        // Trigger CSS reflow to start animation from 0% each submit
        const confBar = document.getElementById('confidence-bar');
        confBar.style.width = '0%';
        
        setTimeout(() => {
            const style = document.createElement('style');
            style.innerHTML = `.progress-bar::after { width: ${confidence}% !important; }`;
            document.head.appendChild(style);
        }, 50);

        const statusIndicator = document.getElementById('status-indicator');
        if (isHealthy) {
            statusIndicator.className = 'status-indicator healthy';
            statusIndicator.innerHTML = '<i class="fa-solid fa-shield-check"></i> Bitki Sağlıklı Görünüyor';
        } else {
            statusIndicator.className = 'status-indicator disease';
            statusIndicator.innerHTML = '<i class="fa-solid fa-viruses"></i> Hastalık Tespit Edildi';
        }
    }

    resetBtn.addEventListener('click', () => {
        resetUploadState();
    });
});
