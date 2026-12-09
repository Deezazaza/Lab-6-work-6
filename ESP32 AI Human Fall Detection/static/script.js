
let previousFallState = false;

async function updateDashboard() {

    try {

        const response = await fetch("/api/status");

        if (!response.ok) {
            throw new Error("Server error");
        }

        const data = await response.json();

        const system = document.getElementById("systemStatus");
        const camera = document.getElementById("cameraStatus");
        const esp = document.getElementById("espStatus");
        const alertBox = document.getElementById("alertBox");

        system.textContent = data.system;
        camera.textContent = data.camera;
        esp.textContent = data.esp32;

        document.getElementById("lastEvent").textContent =
            data.last_event;

        if (data.system === "FALL DETECTED") {

            system.style.color = "#f87171";

            alertBox.style.border = "2px solid #ef4444";
            alertBox.style.background = "#451a1a";

            document.getElementById("alertText").textContent =
                "Fall detected! Please check the person.";

            if (!previousFallState) {
                playAlert();
            }

            previousFallState = true;

        } else {

            system.style.color = "#4ade80";

            alertBox.style.border = "none";
            alertBox.style.background = "#1e293b";

            document.getElementById("alertText").textContent =
                "No fall detected";

            previousFallState = false;
        }

        renderEvents(data.events);

    } catch (error) {

        console.error("Dashboard error:", error);

        document.getElementById("systemStatus").textContent =
            "SERVER DISCONNECTED";
    }
}


function renderEvents(events) {

    const list = document.getElementById("eventList");

    if (!events || events.length === 0) {

        list.innerHTML = '<p class="empty">No events yet</p>';

        return;
    }

    list.innerHTML = events.map(event => `
        <div class="event">
            <div>
                <strong>${escapeHTML(event.message)}</strong>
                <div class="event-time">${escapeHTML(event.time)}</div>
            </div>
            <span>⚠️</span>
        </div>
    `).join("");
}


function escapeHTML(value) {

    const div = document.createElement("div");

    div.textContent = value;

    return div.innerHTML;
}


function playAlert() {

    try {

        const audio = new AudioContext();

        const oscillator = audio.createOscillator();

        const gain = audio.createGain();

        oscillator.connect(gain);
        gain.connect(audio.destination);

        oscillator.frequency.value = 880;
        gain.gain.value = 0.15;

        oscillator.start();

        setTimeout(() => {

            oscillator.stop();

            audio.close();

        }, 500);

    } catch (error) {

        console.log("Audio not available");
    }
}


updateDashboard();

setInterval(updateDashboard, 1000);
