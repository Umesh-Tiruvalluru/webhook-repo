const API_URL = "/events";
const POLL_INTERVAL = 15000; // 15 seconds

async function fetchEvents() {
	try {
		const response = await fetch(API_URL);
		const events = await response.json();
		renderEvents(events);
	} catch (error) {
		console.error("Error fetching events:", error);
	}
}

function renderEvents(events) {
	const list = document.getElementById("activity-list");
	list.innerHTML = "";

	events.forEach((event) => {
		const li = document.createElement("li");
		li.textContent = formatEvent(event);
		list.appendChild(li);
	});
}

function formatEvent(event) {
	const time = formatTimestamp(event.timestamp);

	switch (event.action) {
		case "PUSH":
			return `${event.author} pushed to "${event.to_branch}" on ${time}`;

		case "PULL_REQUEST":
			return `${event.author} submitted a pull request from "${event.from_branch}" to "${event.to_branch}" on ${time}`;

		case "MERGE":
			return `${event.author} merged branch "${event.from_branch}" to "${event.to_branch}" on ${time}`;

		default:
			return `${event.author} performed ${event.action} on ${time}`;
	}
}

function formatTimestamp(isoString) {
	const date = new Date(isoString);
	return date.toUTCString();
}

// Initial load
fetchEvents();

// Poll every 15 seconds
setInterval(fetchEvents, POLL_INTERVAL);
