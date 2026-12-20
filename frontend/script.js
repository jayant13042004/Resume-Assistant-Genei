
/* =========================================
   CONFIGURATION
========================================= */

const API_BASE = (
  window.RESUME_GENIE_API_URL ||
  "https://resume-assistant-api-p3zw.onrender.com"
  // "http://127.0.0.1:8000"
).replace(/\/$/, "");

let resume = null;
let history = [];
let isChatting = false;


/* =========================================
   DOM HELPERS
========================================= */

const $ = id => document.getElementById(id);

const info = {
  scorer: [
    "Resume Scorer",
    "Get an honest, detailed evaluation of your resume and discover where you can improve."
  ],
  ats: [
    "ATS Checker",
    "Understand how well your resume matches your target job."
  ],
  cover: [
    "Cover Letter Generator",
    "Create a personalized cover letter based on your actual experience."
  ],
  chat: [
    "Career Advisor",
    "Get personalized career guidance and professional advice."
  ]
};


/* =========================================
   API CREDENTIALS
========================================= */

function getCredentials() {
  const provider = $("aiProvider").value;
  const apiKey = $("apiKey").value.trim();

  if (!apiKey) {
    alert("Please enter your " + (provider === "gemini" ? "Gemini" : "Groq") + " API key.");
    $("apiKey").focus();
    return null;
  }

  return { provider, api_key: apiKey };
}


/* =========================================
   MARKDOWN RENDERING
========================================= */

marked.setOptions({
  gfm: true,
  breaks: true
});

function renderMarkdown(text) {
  const html = marked.parse(text || "");

  return DOMPurify.sanitize(html, {
    USE_PROFILES: {
      html: true
    }
  });
}

function renderOutput(element, text) {
  element.innerHTML = `
    <div class="markdown-body">
      ${renderMarkdown(text)}
    </div>
  `;
}


/* =========================================
   ICON INITIALIZATION
========================================= */

function refreshIcons() {
  if (window.lucide) {
    lucide.createIcons();
  }
}

refreshIcons();


/* =========================================
   PAGE NAVIGATION
========================================= */

document.querySelectorAll(".nav-item").forEach(button => {
  button.addEventListener("click", () => {
    const page = button.dataset.page;

    document.querySelectorAll(".nav-item").forEach(item => {
      item.classList.toggle("active", item === button);
    });

    document.querySelectorAll(".page").forEach(section => {
      section.classList.remove("active");
    });

    $(page).classList.add("active");

    $("title").textContent = info[page][0];
    $("desc").textContent = info[page][1];
    $("breadcrumbTitle").textContent = info[page][0];

    window.scrollTo({
      top: 0,
      behavior: "smooth"
    });
  });
});


/* =========================================
   RESUME UPLOAD
========================================= */

const resumeInput = $("resumeFile");
const uploadCard = $("uploadCard");

resumeInput.addEventListener("change", () => {
  const file = resumeInput.files[0];

  if (!file) return;

  if (
    file.type !== "application/pdf" &&
    !file.name.toLowerCase().endsWith(".pdf")
  ) {
    alert("Please upload a PDF resume.");
    resumeInput.value = "";
    resume = null;
    updateUploadUI();
    return;
  }

  resume = file;
  updateUploadUI();
});


function updateUploadUI() {
  const heading = $("uploadHeading");
  const description = $("uploadDescription");
  const status = $("fileStatus");

  if (resume) {
    heading.textContent = "Resume uploaded";
    description.textContent = "Ready for AI analysis";

    status.innerHTML = `
      <i data-lucide="file-check"></i>
      <span>${escapeHTML(resume.name)}</span>
    `;
  } else {
    heading.textContent = "Upload your resume";
    description.textContent = "PDF format · Click or drag & drop";

    status.innerHTML = `
      <i data-lucide="file-text"></i>
      <span>No file selected</span>
    `;
  }

  refreshIcons();
}


function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;"
  })[char]);
}


uploadCard.addEventListener("click", () => {
  resumeInput.click();
});

uploadCard.addEventListener("dragover", event => {
  event.preventDefault();
  uploadCard.classList.add("dragging");
});

uploadCard.addEventListener("dragleave", () => {
  uploadCard.classList.remove("dragging");
});

uploadCard.addEventListener("drop", event => {
  event.preventDefault();
  uploadCard.classList.remove("dragging");

  const file = event.dataTransfer.files[0];

  if (!file) return;

  if (
    file.type !== "application/pdf" &&
    !file.name.toLowerCase().endsWith(".pdf")
  ) {
    alert("Please upload a PDF resume.");
    return;
  }

  const transfer = new DataTransfer();
  transfer.items.add(file);

  resumeInput.files = transfer.files;
  resumeInput.dispatchEvent(new Event("change"));
});


/* =========================================
   VALIDATION
========================================= */

function checkResume() {
  if (!resume) {
    alert("Please upload your resume PDF first.");

    uploadCard.scrollIntoView({
      behavior: "smooth",
      block: "center"
    });

    return false;
  }

  return true;
}


/* =========================================
   LOADING STATE
========================================= */

function showLoading(element, message) {
  element.classList.remove("hidden");

  element.innerHTML = `
    <div class="loading-state">
      <div class="loading-spinner"></div>
      <span>${escapeHTML(message)}</span>
    </div>
  `;
}


/* =========================================
   STREAMING API REQUESTS
========================================= */

async function stream(endpoint, fields, output, button) {
  if (!checkResume()) return;

  const credentials = getCredentials();
  if (!credentials) return;

  showLoading(output, "Analyzing your information...");

  button.disabled = true;

  const originalHTML = button.innerHTML;

  button.innerHTML = `
    <span class="loading-spinner"></span>
    Processing...
  `;

  const formData = new FormData();

  formData.append("resume", resume);
  formData.append("provider", credentials.provider);
  formData.append("api_key", credentials.api_key);

  Object.entries(fields).forEach(([key, value]) => {
    formData.append(key, value);
  });

  try {
    const response = await fetch(API_BASE + endpoint, {
      method: "POST",
      body: formData
    });

    if (!response.ok) {
      const data = await response.json().catch(() => ({}));

      throw new Error(
        data.detail || `Request failed (${response.status})`
      );
    }

    if (!response.body) {
      throw new Error("Streaming is not supported by this response.");
    }

    output.innerHTML = `
      <div class="markdown-body"></div>
    `;

    const markdownContainer = output.querySelector(".markdown-body");
    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    let fullText = "";

    while (true) {
      const { value, done } = await reader.read();

      if (done) break;

      fullText += decoder.decode(value, {
        stream: true
      });

      markdownContainer.innerHTML = renderMarkdown(fullText);
    }

    fullText += decoder.decode();
    markdownContainer.innerHTML = renderMarkdown(fullText);

    if (!fullText.trim()) {
      markdownContainer.textContent = "No response was generated.";
    }

  } catch (error) {
    output.innerHTML = `
      <div class="markdown-body">
        <h3>Something went wrong</h3>
        <p>${escapeHTML(error.message)}</p>
        <p>Please check your API key, provider and backend, then try again.</p>
      </div>
    `;

    console.error("API error:", error);

  } finally {
    button.disabled = false;
    button.innerHTML = originalHTML;

    refreshIcons();
  }
}


/* =========================================
   RESUME SCORER
========================================= */

$("scoreBtn").addEventListener("click", () => {
  stream(
    "/api/resume-score",
    {},
    $("scoreOut"),
    $("scoreBtn")
  );
});


/* =========================================
   ATS CHECKER
========================================= */

$("atsBtn").addEventListener("click", () => {
  const jobDescription = $("atsJob").value.trim();

  if (!jobDescription) {
    alert("Please paste the job description.");
    $("atsJob").focus();
    return;
  }

  stream(
    "/api/ats-check",
    {
      job_description: jobDescription
    },
    $("atsOut"),
    $("atsBtn")
  );
});


/* =========================================
   COVER LETTER
========================================= */

$("coverBtn").addEventListener("click", () => {
  const jobDescription = $("coverJob").value.trim();

  if (!jobDescription) {
    alert("Please paste the job description.");
    $("coverJob").focus();
    return;
  }

  stream(
    "/api/cover-letter",
    {
      job_description: jobDescription
    },
    $("coverOut"),
    $("coverBtn")
  );
});


/* =========================================
   CHAT MESSAGE HELPERS
========================================= */

function addMessage(text, role) {
  const row = document.createElement("div");
  row.className = `message-row ${role}-row`;

  const avatar = document.createElement("div");
  avatar.className = "message-avatar";

  avatar.innerHTML = role === "assistant"
    ? '<i data-lucide="bot"></i>'
    : '<i data-lucide="user-round"></i>';

  const bubble = document.createElement("div");
  bubble.className = `bubble ${role}`;

  if (role === "assistant") {
    bubble.innerHTML = `
      <div class="message-sender">AI CAREER ADVISOR</div>
      <div class="markdown-body"></div>
    `;

    if (text) {
      bubble.querySelector(".markdown-body").innerHTML =
        renderMarkdown(text);
    }
  } else {
    bubble.innerHTML = `
      <div class="message-sender">YOU</div>
      <div class="user-message-text"></div>
    `;

    bubble.querySelector(".user-message-text").textContent = text;
  }

  row.append(avatar, bubble);
  $("messages").appendChild(row);

  refreshIcons();
  $("messages").scrollTop = $("messages").scrollHeight;

  return bubble;
}


/* =========================================
   CAREER CHATBOT
========================================= */

$("chatForm").addEventListener("submit", async event => {
  event.preventDefault();

  if (isChatting) return;

  const question = $("chatInput").value.trim();

  if (!question) return;
  if (!checkResume()) return;

  const credentials = getCredentials();
  if (!credentials) return;

  isChatting = true;

  $("chatInput").value = "";

  addMessage(question, "user");

  const output = addMessage("", "assistant");
  const markdownContainer = output.querySelector(".markdown-body");
  const sendButton = $("chatForm").querySelector("button");

  sendButton.disabled = true;

  const formData = new FormData();

  formData.append("resume", resume);
  formData.append("question", question);
  formData.append("history", JSON.stringify(history));
  formData.append("provider", credentials.provider);
  formData.append("api_key", credentials.api_key);

  try {
    const response = await fetch(
      API_BASE + "/api/career-chat",
      {
        method: "POST",
        body: formData
      }
    );

    if (!response.ok) {
      const data = await response.json().catch(() => ({}));

      throw new Error(
        data.detail || `Request failed (${response.status})`
      );
    }

    if (!response.body) {
      throw new Error("Streaming is not supported by this response.");
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    let answer = "";

    while (true) {
      const { value, done } = await reader.read();

      if (done) break;

      answer += decoder.decode(value, {
        stream: true
      });

      markdownContainer.innerHTML = renderMarkdown(answer);
      $("messages").scrollTop = $("messages").scrollHeight;
    }

    answer += decoder.decode();
    markdownContainer.innerHTML = renderMarkdown(answer);

    if (!answer.trim()) {
      markdownContainer.textContent = "No response was generated.";
    }

    history.push(
      {
        role: "user",
        content: question
      },
      {
        role: "assistant",
        content: answer
      }
    );

  } catch (error) {
    markdownContainer.innerHTML = `
      <h3>Unable to respond</h3>
      <p>${escapeHTML(error.message)}</p>
    `;

    console.error("Chat error:", error);

  } finally {
    isChatting = false;

    sendButton.disabled = false;

    $("chatInput").focus();
    $("messages").scrollTop = $("messages").scrollHeight;
  }
});


/* =========================================
   INITIALIZATION
========================================= */

updateUploadUI();
refreshIcons();
