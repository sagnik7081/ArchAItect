const API_BASE = "http://127.0.0.1:8000";
const token = localStorage.getItem("token");

const createProjectForm = document.getElementById("createProjectForm");
const projectList = document.getElementById("projectList");
const logoutBtn = document.getElementById("logoutBtn");

// 🔒 Auth check
if (!token) {
    window.location.href = "login.html";
}

// ---------------------------
// Load projects from backend
// ---------------------------
async function loadProjects() {
    const res = await fetch(`${API_BASE}/projects/`, {
        headers: {
            Authorization: `Bearer ${token}`
        }
    });

    const projects = await res.json();
    renderProjects(projects);
}

loadProjects();

// ---------------------------
// Create project
// ---------------------------
createProjectForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const name = document.getElementById("projectName").value;
    const requirements = document.getElementById("requirements").value;

    await fetch(`${API_BASE}/projects/`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({ name, requirements })
    });

    createProjectForm.reset();
    loadProjects();
});

// ---------------------------
// Render project list
// ---------------------------
function renderProjects(projects) {
    projectList.innerHTML = "";

    if (projects.length === 0) {
        projectList.innerHTML = '<li style="color: var(--text-muted); cursor: default; background: transparent; border: 1px dashed var(--border-color);">No projects yet. Create your first one!</li>';
        return;
    }

    projects.forEach(project => {
        const li = document.createElement("li");
        li.textContent = project.name;

        li.onclick = () => {
            localStorage.setItem("currentProject", JSON.stringify(project));
            window.location.href = "project.html";
        };

        projectList.appendChild(li);
    });
}

// ---------------------------
// Logout
// ---------------------------
logoutBtn.addEventListener("click", () => {
    localStorage.clear();
    window.location.href = "login.html";
});
