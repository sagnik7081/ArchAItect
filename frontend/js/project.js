const API_BASE = "http://127.0.0.1:8000/projects";
const token = localStorage.getItem("token");

if (!token) window.location.href = "login.html";

const project = JSON.parse(localStorage.getItem("currentProject"));
if (!project) window.location.href = "dashboard.html";

const output = document.getElementById("output");
const backBtn = document.getElementById("backBtn");
const analyzeBtn = document.getElementById("analyzeBtn");
const architectureBtn = document.getElementById("architectureBtn");
const diagramBtn = document.getElementById("diagramBtn");
const explainBtn = document.getElementById("explainBtn");
const downloadSvgBtn = document.getElementById("downloadSvgBtn");
const scoreBtn = document.getElementById("scoreBtn");
const improveBtn = document.getElementById("improveBtn");
const costBtn = document.getElementById("costBtn");
const reportBtn = document.getElementById("reportBtn");
const deleteVersionBtn = document.getElementById("deleteVersionBtn");

const dashboard = document.getElementById("qualityDashboard");
const scoreBarCanvas = document.getElementById("scoreBarChart");
const scoreTrendCanvas = document.getElementById("scoreTrendChart");

let barChart = null;
let trendChart = null;

const versionSelect = document.getElementById("versionSelect");
const fromVersion = document.getElementById("fromVersion");
const toVersion = document.getElementById("toVersion");
const compareBtn = document.getElementById("compareBtn");

document.getElementById("projectTitle").textContent = project.name;

// ---------------- BACK ----------------
backBtn.onclick = () => window.location.href = "dashboard.html";

// ---------------- LOAD VERSIONS ----------------
async function loadVersions() {
    const res = await fetch(
        `${API_BASE}/${project.id}/architecture/versions`,
        { headers: { Authorization: `Bearer ${token}` } }
    );

    const versions = await res.json();

    versionSelect.innerHTML = `<option value="">Select Architecture Version</option>`;
    fromVersion.innerHTML = `<option value="">From Version</option>`;
    toVersion.innerHTML = `<option value="">To Version</option>`;

    versions.forEach(v => {
        versionSelect.innerHTML += `<option value="${v.version}">v${v.version}</option>`;
        fromVersion.innerHTML += `<option value="${v.version}">v${v.version}</option>`;
        toVersion.innerHTML += `<option value="${v.version}">v${v.version}</option>`;
    });
}
loadVersions();

// ---------------- VIEW SINGLE VERSION ----------------
versionSelect.onchange = async () => {
    if (!versionSelect.value) return;

    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">⏳</div><p>Loading version...</p></div>';

    const res = await fetch(
        `${API_BASE}/${project.id}/architecture/version/${versionSelect.value}`,
        { headers: { Authorization: `Bearer ${token}` } }
    );

    const data = await res.json();

    output.innerHTML = `
        <h3>🏗️ Architecture (v${data.version})</h3>
        <pre>${JSON.stringify(data.architecture, null, 2)}</pre>

        <div class="mermaid">
${data.diagram}
        </div>

        <h3>💡 Explanation</h3>
        <pre>${data.explanation}</pre>
    `;

    mermaid.init(undefined, output.querySelectorAll(".mermaid"));
};

// ---------------- COMPARE VERSIONS ----------------
compareBtn.onclick = async () => {
    if (!fromVersion.value || !toVersion.value) {
        alert("Select both versions");
        return;
    }

    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">🔄</div><p>Comparing versions...</p></div>';

    const res = await fetch(
        `${API_BASE}/${project.id}/architecture/compare?from_version=${fromVersion.value}&to_version=${toVersion.value}`,
        { headers: { Authorization: `Bearer ${token}` } }
    );

    const data = await res.json();

    output.innerHTML = `
        <h3>🔄 Version Comparison</h3>

        <h4 style="color: var(--success);">✅ Added</h4>
        <pre>${JSON.stringify(data.added, null, 2)}</pre>

        <h4 style="color: var(--danger);">❌ Removed</h4>
        <pre>${JSON.stringify(data.removed, null, 2)}</pre>

        <h4 style="color: var(--warning);">🔄 Modified</h4>
        <pre>${JSON.stringify(data.modified, null, 2)}</pre>

        <h3>🤖 AI Summary</h3>
        <pre>${data.ai_summary}</pre>
    `;
};


// ---------------- ANALYZE ----------------
analyzeBtn.onclick = async () => {
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">🔍</div><p>Analyzing requirements...</p></div>';
    const res = await fetch(`${API_BASE}/${project.id}/analyze`, {
        headers: { Authorization: `Bearer ${token}` }
    });
    const data = await res.json();
    output.innerHTML = `<h3>🔍 Analysis Results</h3><pre>${JSON.stringify(data.analysis, null, 2)}</pre>`;
};

// ---------------- ARCHITECTURE ----------------
architectureBtn.onclick = async () => {
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">🏗️</div><p>Generating architecture...</p></div>';
    const res = await fetch(`${API_BASE}/${project.id}/architecture`, {
        headers: { Authorization: `Bearer ${token}` }
    });
    const data = await res.json();
    output.innerHTML = `<h3>🏗️ Generated Architecture</h3><pre>${JSON.stringify(data.architecture, null, 2)}</pre>`;
    loadVersions();
};

// ---------------- DIAGRAM ----------------
diagramBtn.onclick = async () => {
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">📐</div><p>Generating diagram...</p></div>';
    const res = await fetch(`${API_BASE}/${project.id}/architecture/diagram`, {
        headers: { Authorization: `Bearer ${token}` }
    });
    const data = await res.json();

    output.innerHTML = `
        <h3>📐 Architecture Diagram</h3>
        <div class="mermaid">
${data.diagram}
        </div>
    `;
    mermaid.init(undefined, output.querySelectorAll(".mermaid"));
};

// ---------------- EXPLAIN ----------------
explainBtn.onclick = async () => {
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">💡</div><p>Generating explanation...</p></div>';
    const res = await fetch(`${API_BASE}/${project.id}/architecture/explain`, {
        headers: { Authorization: `Bearer ${token}` }
    });
    const data = await res.json();
    output.innerHTML = `<h3>💡 Architecture Explanation</h3><pre>${data.explanation}</pre>`;
};

// ---------------- ⭐ SCORE ARCHITECTURE ----------------
scoreBtn.onclick = async () => {
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">⭐</div><p>Scoring architecture...</p></div>';
    dashboard.style.display = "none";

    // ---------- LATEST SCORE ----------
    const scoreRes = await fetch(
        `${API_BASE}/${project.id}/architecture/score`,
        { headers: { Authorization: `Bearer ${token}` } }
    );
    const score = await scoreRes.json();

    dashboard.style.display = "block";
    output.innerHTML = "";

    if (barChart) barChart.destroy();
    if (trendChart) trendChart.destroy();

    // Chart colors
    const chartColors = {
        bar: '#0ea5e9',
        lines: ['#0ea5e9', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444']
    };

    // BAR CHART
    barChart = new Chart(scoreBarCanvas, {
        type: "bar",
        data: {
            labels: ["Scalability", "Security", "Cost", "Reliability", "Maintainability"],
            datasets: [{
                label: "Score (out of 10)",
                data: [
                    score.scalability_score,
                    score.security_score,
                    score.cost_score,
                    score.reliability_score,
                    score.maintainability_score
                ],
                backgroundColor: chartColors.bar,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            scales: { 
                y: { 
                    beginAtZero: true, 
                    max: 10,
                    grid: { color: 'rgba(148, 163, 184, 0.1)' }
                },
                x: {
                    grid: { display: false }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });

    // ---------- SCORE TREND ----------
    const trendRes = await fetch(
        `${API_BASE}/${project.id}/architecture/score-trend`,
        { headers: { Authorization: `Bearer ${token}` } }
    );
    const trendData = await trendRes.json();
    const trend = trendData.trend;

    trendChart = new Chart(scoreTrendCanvas, {
        type: "line",
        data: {
            labels: trend.map(v => `v${v.version}`),
            datasets: [
                { label: "Scalability", data: trend.map(v => v.scalability), borderColor: chartColors.lines[0], tension: 0.4 },
                { label: "Security", data: trend.map(v => v.security), borderColor: chartColors.lines[1], tension: 0.4 },
                { label: "Cost", data: trend.map(v => v.cost), borderColor: chartColors.lines[2], tension: 0.4 },
                { label: "Reliability", data: trend.map(v => v.reliability), borderColor: chartColors.lines[3], tension: 0.4 },
                { label: "Maintainability", data: trend.map(v => v.maintainability), borderColor: chartColors.lines[4], tension: 0.4 }
            ]
        },
        options: {
            responsive: true,
            scales: { 
                y: { 
                    min: 0, 
                    max: 10,
                    grid: { color: 'rgba(148, 163, 184, 0.1)' }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
};



// ---------------- 🔥 IMPROVE ARCHITECTURE ----------------
improveBtn.onclick = async () => {
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">🚀</div><p>Improving architecture with AI...</p></div>';

    const res = await fetch(
        `${API_BASE}/${project.id}/architecture/improve`,
        { headers: { Authorization: `Bearer ${token}` } }
    );

    const data = await res.json();
    output.innerHTML = `<h3>🚀 Improved Architecture</h3><pre>${JSON.stringify(data.architecture, null, 2)}</pre>`;
    loadVersions();
};

// ---------------- 💰 ESTIMATE COST ----------------
costBtn.onclick = async () => {
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">💰</div><p>Estimating cloud cost...</p></div>';

    const res = await fetch(
        `${API_BASE}/${project.id}/architecture/cost`,
        { headers: { Authorization: `Bearer ${token}` } }
    );

    const data = await res.json();
    output.innerHTML = `
        <h3>💰 Cloud Cost Estimation</h3>
        <pre>${JSON.stringify(data, null, 2)}</pre>
    `;
};



// ---------------- DOWNLOAD SVG ----------------
downloadSvgBtn.onclick = () => {
    const svg = document.querySelector(".mermaid svg");
    if (!svg) return alert("Generate diagram first");

    const blob = new Blob([svg.outerHTML], { type: "image/svg+xml" });
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = `${project.name}-architecture.svg`;
    a.click();

    URL.revokeObjectURL(url);
};




reportBtn.onclick = async () => {
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div class="loading" style="font-size: 32px;">📄</div><p>Generating architecture report...</p></div>';

    const res = await fetch(
        `${API_BASE}/${project.id}/architecture/report`,
        { headers: { Authorization: `Bearer ${token}` } }
    );

    const data = await res.json();

    const report = `
PROJECT: ${data.project}

=====================
ARCHITECTURE
=====================
${JSON.stringify(data.architecture, null, 2)}

=====================
SCORES
=====================
Scalability:     ${data.score.scalability_score}/10
Security:        ${data.score.security_score}/10
Cost:            ${data.score.cost_score}/10
Reliability:     ${data.score.reliability_score}/10
Maintainability: ${data.score.maintainability_score}/10

=====================
RISKS
=====================
${JSON.stringify(data.score.risks, null, 2)}

=====================
IMPROVEMENTS
=====================
${JSON.stringify(data.score.improvement_suggestions, null, 2)}

=====================
CLOUD COST
=====================
${JSON.stringify(data.cost, null, 2)}

=====================
EXPLANATION
=====================
${data.explanation}
    `;

    const blob = new Blob([report], { type: "text/plain" });
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = `${project.name}-architecture-report.txt`;
    a.click();

    URL.revokeObjectURL(url);
    
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--success);"><div style="font-size: 48px; margin-bottom: 16px;">✅</div><p>Report downloaded successfully!</p></div>';
};



// ---------------- 🗑 DELETE ARCHITECTURE VERSION ----------------
deleteVersionBtn.onclick = async () => {
    const version = versionSelect.value;

    if (!version) {
        alert("Please select a version to delete");
        return;
    }

    const confirmDelete = confirm(
        `Are you sure you want to delete architecture version v${version}?`
    );

    if (!confirmDelete) return;

    const res = await fetch(
        `${API_BASE}/${project.id}/architecture/version/${version}`,
        {
            method: "DELETE",
            headers: {
                Authorization: `Bearer ${token}`
            }
        }
    );

    if (!res.ok) {
        const err = await res.text();
        alert(err || "Failed to delete version");
        return;
    }

    alert(`Architecture version v${version} deleted`);

    // Reload versions + clear output
    loadVersions();
    output.innerHTML = '<div style="text-align: center; padding: 40px; color: var(--text-muted);"><div style="font-size: 48px; margin-bottom: 16px; opacity: 0.5;">🎯</div><p>Select an action above to generate architecture insights</p></div>';
};
