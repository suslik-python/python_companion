function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
        const cookies = document.cookie.split(";");
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + "=")) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

document.addEventListener("DOMContentLoaded", () => {
    const burgerBtn = document.getElementById("burgerBtn");
    const mobileMenu = document.getElementById("mobileMenu");

    if (burgerBtn && mobileMenu) {
        burgerBtn.addEventListener("click", () => {
            mobileMenu.classList.toggle("active");
        });
    }

    const revealElements = document.querySelectorAll(".reveal");

    const revealOnScroll = () => {
        const triggerBottom = window.innerHeight * 0.88;

        revealElements.forEach((el) => {
            const rect = el.getBoundingClientRect();
            if (rect.top < triggerBottom) {
                el.classList.add("active");
            }
        });
    };

    revealOnScroll();
    window.addEventListener("scroll", revealOnScroll);
});

document.addEventListener("DOMContentLoaded", () => {
    const runBtn = document.getElementById("runCodeBtn");
    const codeEditor = document.getElementById("codeEditor");
    const terminalOutput = document.getElementById("terminalOutput");
    const hiddenOutput = document.getElementById("hiddenOutput");

    if (runBtn && codeEditor && terminalOutput && hiddenOutput) {
        runBtn.addEventListener("click", () => {
            const code = codeEditor.value.trim();

            if (!code) {
                terminalOutput.textContent = "Ошибка: код пуст.";
                hiddenOutput.value = "Ошибка: код пуст.";
                return;
            }

            let result = "Код принят.\n";
            result += "Это демо-терминал интерфейса.\n";
            result += "Текущий код:\n\n";
            result += code;

            terminalOutput.textContent = result;
            hiddenOutput.value = result;
        });
    }
});

const elements = document.querySelectorAll(".fade-in");

window.addEventListener("scroll", () => {
    elements.forEach(el => {
        const rect = el.getBoundingClientRect();
        if (rect.top < window.innerHeight - 100) {
            el.classList.add("visible");
        }
    });
});

document.addEventListener("DOMContentLoaded", () => {
    const fadeElements = document.querySelectorAll(".fade-in");

    const showOnScroll = () => {
        fadeElements.forEach((element) => {
            const rect = element.getBoundingClientRect();
            if (rect.top < window.innerHeight - 80) {
                element.classList.add("visible");
            }
        });
    };

    showOnScroll();
    window.addEventListener("scroll", showOnScroll);
});

document.addEventListener("DOMContentLoaded", () => {
    const runBtn = document.getElementById("runCodeBtn");
    const codeEditor = document.getElementById("codeEditor");
    const terminalOutput = document.getElementById("terminalOutput");

    const taskId = runBtn.dataset.task;

    runBtn.addEventListener("click", () => {
        fetch(`/run-code/${taskId}/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": getCookie("csrftoken"),
            },
            body: "code=" + encodeURIComponent(codeEditor.value)
        })
        .then(res => res.json())
        .then(data => {

            let result = "";

            result += ">>> Результат:\n";
            result += data.output + "\n\n";

            if (data.is_correct) {
                result += "✅ Правильно!\n";
                terminalOutput.style.color = "#22c55e";
            } else {
                result += "❌ Ошибка\n";

                if (data.expected) {
                    result += "\nОжидалось:\n" + data.expected;
                }

                terminalOutput.style.color = "#ef4444";
            }

            terminalOutput.textContent = result;
        });
    });
});

const code = editor.getValue();