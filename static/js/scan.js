/* =========================================================
   ATTENDX - LIVE SCAN
   COMPUTER CAMERA + PHONE/IP CAMERA
========================================================= */


/* =========================================================
   ELEMENTS
========================================================= */

const video = document.getElementById("cam-video");
const ipCamera = document.getElementById("ip-camera");
const canvas = document.getElementById("cam-canvas");

const placeholder = document.getElementById("cam-placeholder");
const toggleButton = document.getElementById("scan-toggle");

const statusText = document.getElementById("status-text");
const statusPill = document.getElementById("status-pill");

const scanRing = document.getElementById("scan-ring");

const resultCard = document.getElementById("result-card");
const todayList = document.getElementById("today-list");

const cameraOptions = document.querySelectorAll(
    'input[name="camera"]'
);


/* =========================================================
   SETTINGS
========================================================= */

const IP_CAMERA_URL =
    "http://10.47.84.101:8080/video";

const RECOGNITION_INTERVAL = 1500;


/* =========================================================
   STATE
========================================================= */

let webcamStream = null;
let cameraRunning = false;

let recognitionTimer = null;
let recognitionBusy = false;


/* =========================================================
   SELECTED CAMERA
========================================================= */

function selectedCamera() {

    const selected = document.querySelector(
        'input[name="camera"]:checked'
    );

    return selected
        ? selected.value
        : "webcam";
}


/* =========================================================
   START COMPUTER CAMERA
========================================================= */

async function startWebcam() {

    try {

        stopIPCamera();

        if (
            !navigator.mediaDevices ||
            !navigator.mediaDevices.getUserMedia
        ) {

            statusText.textContent =
                "Camera is not supported by this browser.";

            return;
        }


        webcamStream =
            await navigator.mediaDevices.getUserMedia({

                video: {
                    facingMode: "user"
                },

                audio: false
            });


        video.srcObject = webcamStream;

        video.style.display = "block";
        ipCamera.style.display = "none";

        placeholder.style.display = "none";

        scanRing.style.display = "block";


        cameraRunning = true;

        toggleButton.textContent =
            "Stop camera";

        statusText.textContent =
            "Computer camera active";


        startRecognition();

    }

    catch (error) {

        console.error(
            "Computer camera error:",
            error
        );

        cameraRunning = false;

        video.style.display = "none";

        placeholder.style.display = "flex";

        scanRing.style.display = "none";

        statusText.textContent =
            "Unable to access computer camera";
    }
}


/* =========================================================
   START PHONE / IP CAMERA
========================================================= */

function startIPCamera() {

    stopWebcam();

    video.srcObject = null;
    video.style.display = "none";


    /*
       Keep the IP camera inside the
       original .cam-frame.
    */

    ipCamera.src = IP_CAMERA_URL;

    ipCamera.style.display = "block";

    ipCamera.style.position = "absolute";
    ipCamera.style.inset = "0";

    ipCamera.style.width = "100%";
    ipCamera.style.height = "100%";

    ipCamera.style.objectFit = "cover";


    placeholder.style.display = "none";

    scanRing.style.display = "block";


    cameraRunning = true;

    toggleButton.textContent =
        "Stop camera";

    statusText.textContent =
        "Phone camera active";


    /*
       IMPORTANT:
       IP camera recognition is now handled
       directly by Flask/OpenCV.

       We DO NOT use canvas for IP camera.
    */

    startRecognition();
}


/* =========================================================
   STOP WEBCAM
========================================================= */

function stopWebcam() {

    if (!webcamStream) {
        return;
    }

    webcamStream
        .getTracks()
        .forEach(function(track) {

            track.stop();

        });

    webcamStream = null;
}


/* =========================================================
   STOP IP CAMERA DISPLAY
========================================================= */

function stopIPCamera() {

    if (!ipCamera) {
        return;
    }

    ipCamera.src = "";

    ipCamera.style.display =
        "none";
}


/* =========================================================
   STOP ALL CAMERAS
========================================================= */

function stopCamera() {

    stopRecognition();

    stopWebcam();

    stopIPCamera();


    video.srcObject = null;

    video.style.display =
        "none";

    ipCamera.style.display =
        "none";


    placeholder.style.display =
        "flex";

    scanRing.style.display =
        "none";


    cameraRunning = false;

    toggleButton.textContent =
        "Start camera";

    statusText.textContent =
        "Ready";
}


/* =========================================================
   START SELECTED CAMERA
========================================================= */

async function startSelectedCamera() {

    const type =
        selectedCamera();


    if (type === "ip") {

        startIPCamera();

    }

    else {

        await startWebcam();

    }
}


/* =========================================================
   CAMERA BUTTON
========================================================= */

if (toggleButton) {

    toggleButton.addEventListener(
        "click",
        async function() {

            if (cameraRunning) {

                stopCamera();

            }

            else {

                await startSelectedCamera();

            }

        }
    );
}


/* =========================================================
   CAMERA SWITCH
========================================================= */

cameraOptions.forEach(
    function(option) {

        option.addEventListener(
            "change",
            async function() {

                if (!cameraRunning) {
                    return;
                }

                stopCamera();

                await startSelectedCamera();

            }
        );

    }
);


/* =========================================================
   GET COMPUTER CAMERA FRAME
========================================================= */

function getWebcamFrame() {

    if (!cameraRunning) {
        return null;
    }


    if (
        !video.videoWidth ||
        !video.videoHeight
    ) {

        return null;
    }


    const context =
        canvas.getContext("2d");


    canvas.width =
        video.videoWidth;

    canvas.height =
        video.videoHeight;


    context.drawImage(
        video,
        0,
        0,
        canvas.width,
        canvas.height
    );


    try {

        return canvas.toDataURL(
            "image/jpeg",
            0.75
        );

    }

    catch (error) {

        console.error(
            "Could not create webcam image:",
            error
        );

        return null;
    }
}


/* =========================================================
   RECOGNIZE COMPUTER CAMERA
========================================================= */

async function recognizeWebcamFrame() {

    const image =
        getWebcamFrame();


    if (!image) {
        return;
    }


    const response =
        await fetch(
            "/scan/recognize",
            {
                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({
                    image: image
                })
            }
        );


    if (!response.ok) {

        throw new Error(
            "Server returned " +
            response.status
        );
    }


    const data =
        await response.json();


    handleRecognitionResponse(data);
}


/* =========================================================
   RECOGNIZE PHONE/IP CAMERA
========================================================= */

async function recognizeIPCameraFrame() {

    /*
       IMPORTANT:

       The browser does NOT capture the IP
       camera into canvas.

       Flask/OpenCV connects directly to:

       http://10.47.84.101:8080/video
    */


    const response =
        await fetch(
            "/scan/recognize_ip",
            {
                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({})
            }
        );


    if (!response.ok) {

        throw new Error(
            "IP recognition server returned " +
            response.status
        );
    }


    const data =
        await response.json();


    handleRecognitionResponse(data);
}


/* =========================================================
   RECOGNITION RESPONSE
========================================================= */

function handleRecognitionResponse(data) {

    if (
        data.ok &&
        data.matched
    ) {

        showRecognitionResult(data);

    }

    else if (data.message) {

        statusText.textContent =
            data.message;
    }
}


/* =========================================================
   RECOGNIZE CURRENT CAMERA
========================================================= */

async function recognizeFrame() {

    if (
        recognitionBusy ||
        !cameraRunning
    ) {

        return;
    }


    recognitionBusy = true;


    try {

        if (
            selectedCamera() === "ip"
        ) {

            await recognizeIPCameraFrame();

        }

        else {

            await recognizeWebcamFrame();

        }

    }

    catch (error) {

        console.error(
            "Recognition error:",
            error
        );


        if (
            selectedCamera() === "ip"
        ) {

            statusText.textContent =
                "Waiting for phone camera...";

        }

    }

    finally {

        recognitionBusy = false;
    }
}


/* =========================================================
   SHOW RECOGNITION RESULT
========================================================= */

function showRecognitionResult(data) {

    const name =
        document.getElementById(
            "result-name"
        );

    const role =
        document.getElementById(
            "result-role"
        );

    const id =
        document.getElementById(
            "result-id"
        );

    const confidence =
        document.getElementById(
            "result-conf"
        );

    const status =
        document.getElementById(
            "result-status"
        );

    const time =
        document.getElementById(
            "result-time"
        );


    name.textContent =
        data.person.name;


    role.textContent =
        data.person.department ||
        "Student";


    id.textContent =
        data.person.id;


    confidence.textContent =
        data.confidence + "%";


    status.textContent =
        data.status;


    time.textContent =
        data.time || "—";


    resultCard.classList.add(
        "show"
    );


    if (data.is_new) {

        statusText.textContent =
            "Face recognized";

    }

    else {

        statusText.textContent =
            "Already marked today";
    }


    addTodayPerson(data);
}


/* =========================================================
   ADD PERSON TO TODAY LIST
========================================================= */

function addTodayPerson(data) {

    if (!todayList) {
        return;
    }


    const personName =
        data.person.name;


    const existingRows =
        todayList.querySelectorAll(
            ".today-row"
        );


    for (
        const row of existingRows
    ) {

        if (
            row.dataset.name ===
            personName
        ) {

            return;
        }
    }


    const empty =
        document.getElementById(
            "today-empty"
        );


    if (empty) {
        empty.remove();
    }


    const row =
        document.createElement(
            "div"
        );


    row.className =
        "today-row";


    row.dataset.name =
        personName;


    row.innerHTML =
        '<div class="a-avatar"></div>' +
        '<div>' +
        escapeHTML(personName) +
        '</div>';


    todayList.prepend(row);
}


/* =========================================================
   HTML SAFETY
========================================================= */

function escapeHTML(value) {

    const div =
        document.createElement(
            "div"
        );

    div.textContent =
        value;

    return div.innerHTML;
}


/* =========================================================
   START RECOGNITION
========================================================= */

function startRecognition() {

    stopRecognition();


    recognitionTimer =
        setInterval(
            recognizeFrame,
            RECOGNITION_INTERVAL
        );


    setTimeout(
        recognizeFrame,
        700
    );
}


/* =========================================================
   STOP RECOGNITION
========================================================= */

function stopRecognition() {

    if (recognitionTimer) {

        clearInterval(
            recognitionTimer
        );

        recognitionTimer = null;
    }


    recognitionBusy = false;
}


/* =========================================================
   INITIAL STATE
========================================================= */

document.addEventListener(
    "DOMContentLoaded",
    function() {

        scanRing.style.display =
            "none";

        video.style.display =
            "none";

        ipCamera.style.display =
            "none";

        placeholder.style.display =
            "flex";

        statusText.textContent =
            "Ready";

    }
);