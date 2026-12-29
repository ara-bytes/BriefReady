
const analyseBtn = document.getElementById("analyseBtn");
const projectInput = document.getElementById("projectInput");
const result = document.getElementById("result");

analyseBtn.addEventListener("click", function () {

    const text = projectInput.value.trim();

    if (text === "") {
        result.innerHTML = "<p>Please enter your project requirements first.</p>";
        return;
    }

    const sentences = text
        .split(/[.!?\n]+/)
        .map(item => item.trim())
        .filter(item => item.length > 0);

    result.innerHTML = `
        <h2>Requirement Analysis</h2>
        <h3>Confirmed Requirements</h3>
        <ul>
            ${sentences.map(item => `<li>${escapeHTML(item)}</li>`).join("")}
        </ul>

        <h3>Unclear Details</h3>
        <p>Further clarification may be required.</p>

        <h3>Missing Details</h3>
        <p>Check the project scope, features and completion criteria.</p>

        <h3>Clarification Questions</h3>
        <ul>
            <li>Who will use this project?</li>
            <li>What are the essential features?</li>
            <li>What is the expected completion criteria?</li>
        </ul>
    `;
});

function escapeHTML(value) {
    return value.replace(/[&<>"']/g, function (char) {
        return {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        }[char];
    });
}
