const video = document.getElementById('video');
const canvas = document.getElementById('canvas');

async function startCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: true
        });

        video.srcObject = stream;

        await video.play();

        setTimeout(() => {
            captureImage();
        }, 1000);

    } catch (error) {
        console.error('Camera Error:', error);
    }
}

async function captureImage() {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    const context = canvas.getContext('2d');

    context.drawImage(video, 0, 0);

    canvas.toBlob(async (blob) => {
        if (!blob) return;

        const formData = new FormData();

        formData.append('image', blob, 'capture.jpg');

        try {
            console.log("SENDING IMAGE TO SERVER");

            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            console.log("SERVER RESPONSE:", response.status);

            const result = await response.json();

            console.log(result);

        } catch (error) {
            console.error('Upload Error:', error);
        }

    }, 'image/jpeg');
}

window.addEventListener('DOMContentLoaded', startCamera);