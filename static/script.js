function fetchEvents() {
    fetch("/events")
        .then(response => response.json())
        .then(data => {
            let container = document.getElementById("events");
            container.innerHTML = "";

            data.forEach(event => {
                let text = "";

                if (event.action === "PUSH") {
                    text = `${event.author} pushed to ${event.to_branch} on ${event.timestamp}`;
                }

                if (event.action === "PULL_REQUEST") {
                    text = `${event.author} submitted a pull request from ${event.from_branch} to ${event.to_branch} on ${event.timestamp}`;
                }

                if (event.action === "MERGE") {
                    text = `${event.author} merged branch ${event.from_branch} to ${event.to_branch} on ${event.timestamp}`;
                }

                let p = document.createElement("p");
                p.innerText = text;
                container.appendChild(p);
            });
        });
}

setInterval(fetchEvents, 15000);
fetchEvents();