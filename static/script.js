console.log("SCRIPT LOADED");
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');

let isUploading = false;

async function startCamera() {
    console.log("START CAMERA CALLED");
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: true
        });

        video.srcObject = stream;

        await video.play();

        setTimeout(captureImage, 1000);

    } catch (error) {
        console.error('Camera Error:', error);
    }
}

async function captureImage() {
    if (isUploading || !video.videoWidth) return;

    isUploading = true;

    try {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        const context = canvas.getContext('2d');
        context.drawImage(video, 0, 0);

        const blob = await new Promise(resolve => {
            canvas.toBlob(resolve, 'image/jpeg', 0.85);
        });

        if (!blob) {
            throw new Error('Image conversion failed');
        }

        const formData = new FormData();
        formData.append('image', blob, 'capture.jpg');

        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || 'Upload failed');
        }

        console.log('Upload Success:', result);

    } catch (error) {
        console.error('Upload Error:', error);

    } finally {
        isUploading = false;
    }
}

window.addEventListener('DOMContentLoaded', startCamera);   