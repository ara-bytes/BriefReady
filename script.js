
const analyseBtn = document.getElementById("analyseBtn");
const projectInput = document.getElementById("projectInput");
const result = document.getElementById("result");

analyseBtn.addEventListener("click", async function () {

    const text = projectInput.value.trim();

    if (!text) {
        result.textContent = "Please enter your project requirements.";
        return;
    }

    analyseBtn.disabled = true;
    analyseBtn.textContent = "Analysing...";
    result.textContent = "AI is analysing your requirements...";

    try {
        const response = await fetch("/analyse", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ text })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Analysis failed");
        }

        const makeList = (items) => {
            if (!Array.isArray(items) || items.length === 0) {
                return "<li>Not specified</li>";
            }

            return items.map(item =>
                `<li>${escapeHTML(item)}</li>`
            ).join("");
        };

        const brief = data.project_brief || {};

        result.innerHTML = `
            <section class="analysis-section">

                <h2>Requirement Analysis</h2>

                <h3>Confirmed Requirements</h3>
                <ul>${makeList(data.confirmed)}</ul>

                <h3>Unclear Details</h3>
                <ul>${makeList(data.unclear)}</ul>

                <h3>Missing Details</h3>
                <ul>${makeList(data.missing)}</ul>

                <h3>Clarification Questions</h3>
                <ul>${makeList(data.questions)}</ul>

            </section>

            <section class="brief-section">

                <h2>Generated Project Brief</h2>

                <label>Project Title</label>
                <input type="text" id="briefTitle"
                    value="${escapeHTML(brief.title || "")}">

                <label>Project Overview</label>
                <textarea id="briefOverview" rows="4">${escapeHTML(brief.overview || "")}</textarea>

                <label>Objectives (one per line)</label>
                <textarea id="briefObjectives" rows="4">${escapeHTML((brief.objectives || []).join("\n"))}</textarea>

                <label>Deliverables (one per line)</label>
                <textarea id="briefDeliverables" rows="4">${escapeHTML((brief.deliverables || []).join("\n"))}</textarea>

                <button id="copyBtn">Copy Project Brief</button>

            </section>
        `;

        document.getElementById("copyBtn")
            .addEventListener("click", async function () {

                const title = document.getElementById("briefTitle").value;
                const overview = document.getElementById("briefOverview").value;
                const objectives = document.getElementById("briefObjectives").value;
                const deliverables = document.getElementById("briefDeliverables").value;

                const briefText = `
PROJECT TITLE
${title}

PROJECT OVERVIEW
${overview}

OBJECTIVES
${objectives}

DELIVERABLES
${deliverables}
`;

                try {
                    await navigator.clipboard.writeText(briefText);
                    this.textContent = "Copied!";
                } catch {
                    this.textContent = "Copy failed";
                }
            });

    } catch (error) {
        result.textContent = error.message;
    } finally {
        analyseBtn.disabled = false;
        analyseBtn.textContent = "Analyse Requirements";
    }
});


function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}
