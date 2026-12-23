// Auth Swap Animation
const toggleLinks = document.querySelectorAll('.toggle-link');
if(toggleLinks) {
    toggleLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const targetId = link.getAttribute('data-target');
            const currentActive = document.querySelector('.form-box.active');
            const targetForm = document.querySelector(`.form-box.${targetId}`);
            
            if(currentActive && targetForm) {
                currentActive.classList.remove('active');
                currentActive.classList.add('slide-out');
                
                setTimeout(() => {
                    currentActive.classList.remove('slide-out');
                    targetForm.classList.add('active');
                }, 500); // match css transition
            }
        });
    });
}

// Multi-Step Form Logic
let currentStep = 1;
const totalSteps = 4;

function showStep(step) {
const progressFill = document.getElementById('progressFill');
if (progressFill) {
    const progressPercentage = ((step - 1) / (totalSteps - 1)) * 100;
    progressFill.style.width = progressPercentage + '%';
}
    // Hide all steps
    document.querySelectorAll('.form-step').forEach(el => el.classList.remove('active'));
    // Show current
    const stepEl = document.getElementById(`step-${step}`);
    if(stepEl) stepEl.classList.add('active');
    
    let currentTitleText = "";

    // Update indicators 
    document.querySelectorAll('.step-indicator').forEach((el, index) => {
        if(index + 1 === step) {
            el.classList.add('active');
            currentTitleText = el.querySelector('.legend').innerText; 
        } else {
            el.classList.remove('active');
        }
    });

    const mainTitle = document.getElementById('form-main-title');
    if(mainTitle) {
        mainTitle.innerText = currentTitleText;
        
        mainTitle.classList.remove('title-animate');
        void mainTitle.offsetWidth;
        mainTitle.classList.add('title-animate');
    }

    // Update buttons
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    
    if(prevBtn) prevBtn.style.display = step === 1 ? 'none' : 'flex';
    if(nextBtn) nextBtn.style.display = step === totalSteps ? 'none' : 'flex';
}

function nextPrev(n) {
    // Basic validation before moving next
    if (n == 1 && !validateForm()) return false;
    
    currentStep += n;
    if (currentStep >= totalSteps) {
        currentStep = totalSteps;
    }
    if (currentStep <= 1) {
        currentStep = 1;
    }
    showStep(currentStep);
}

function validateForm() {
    let valid = true;
    const currentTab = document.getElementById(`step-${currentStep}`);

    // --- Custom Email Validation for Step 1 ---
    if (currentStep === 1) {
        const emailInput = document.getElementById("email_input");
        const emailError = document.getElementById("email_error");
        
        // Strict Email Regex
        const emailPattern = /^[a-zA-Z0-9][a-zA-Z0-9.]{2,}@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;

        if (emailInput && !emailPattern.test(emailInput.value)) {
            emailError.style.display = "block";
            emailError.innerText = "Invalid format! No special characters (!, #, $) allowed.";
            emailInput.style.border = "2px solid #ff4d4d";
            valid = false;
        } else if (emailInput) {
            emailError.style.display = "none";
            emailInput.style.border = "none";
        }
    }
    // ------------------------------------------

    const inputs = currentTab.querySelectorAll('input[required], select[required], textarea[required]');
    inputs.forEach(input => {
        if (!input.checkValidity()) {
            valid = false;
            input.reportValidity();
        }
    });
    
    return valid;
}

// --- Auth Page: Registration Email Validation ---
function validateRegEmail(event) {
    const emailInput = document.getElementById("reg_email_input");
    const emailError = document.getElementById("reg_email_error");
    
    const emailPattern = /^[a-zA-Z0-9][a-zA-Z0-9.]{2,}@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;

    if (emailInput && !emailPattern.test(emailInput.value)) {
        event.preventDefault();
        
        emailError.style.display = "block";
        emailError.innerText = "Invalid format! No special characters (!, #, $) allowed.";
        emailInput.style.border = "2px solid #ff4d4d";
        return false;
    }
    

    if (emailInput) {
        emailError.style.display = "none";
        emailInput.style.border = "none";
    }
    return true;
}

function updatePhoneValidation() {
    const country = document.getElementById("country_code").value;
    const phoneInput = document.getElementById("phone_input");

    if (country === "+880") {
        // Bangladesh: 11 digits
        phoneInput.pattern = "[0-9]{10}";
        phoneInput.minLength = 10;
        phoneInput.maxLength = 10;
        phoneInput.placeholder = "17XXXXXXXX";
        phoneInput.title = "Bangladesh phone number must be exactly 11 digits";
    } else if (country === "+91") {
        // India: 10 digits
        phoneInput.pattern = "[0-9]{10}";
        phoneInput.minLength = 10;
        phoneInput.maxLength = 10;
        phoneInput.placeholder = "98XXXXXXXX";
        phoneInput.title = "Indian phone number must be exactly 10 digits";
    } else if (country === "+1") {
        // USA: 10 digits
        phoneInput.pattern = "[0-9]{10}";
        phoneInput.minLength = 10;
        phoneInput.maxLength = 10;
        phoneInput.placeholder = "202XXXXXXX";
        phoneInput.title = "US phone number must be exactly 10 digits";
    }
    
    phoneInput.value = ""; 
}
function toggleOtherSkill() {
    const skillSelect = document.getElementById("primary_skill");
    const otherInput = document.getElementById("other_skill_input");

    if (skillSelect.value === "others") {
        otherInput.style.display = "block";
        otherInput.required = true;
    } else {
        otherInput.style.display = "none";
        otherInput.required = false;
        otherInput.value = "";
    }
}
function checkPasswordStrength() {
    const password = document.getElementById("reg_password").value;
    const bar = document.getElementById("strength-bar");
    const text = document.getElementById("strength-text");

    let strength = 0;

    // password conditions
    if (password.length >= 8) strength += 1;
    if (password.match(/[a-z]/)) strength += 1;
    if (password.match(/[A-Z]/)) strength += 1;
    if (password.match(/\d/)) strength += 1;
    if (password.match(/[@$!%*?&]/)) strength += 1;


    if (password.length === 0) {
        bar.style.width = "0%";
        text.innerText = "";
    } else if (strength <= 2) {
        bar.style.width = "33%";
        bar.style.background = "#ff4d4d"; // red (Weak)
        text.innerText = "Weak";
        text.style.color = "#ff4d4d";
    } else if (strength === 3 || strength === 4) {
        bar.style.width = "66%";
        bar.style.background = "#ffd700"; // yellow(Normal)
        text.innerText = "Normal";
        text.style.color = "#ffd700";
    } else if (strength === 5) {
        bar.style.width = "100%";
        bar.style.background = "#00cc44"; // green(Strong)
        text.innerText = "Strong";
        text.style.color = "#00cc44";
    }
}
function togglePassword(inputId, iconId) {
    const passwordInput = document.getElementById(inputId);
    const toggleIcon = document.getElementById(iconId);

    if (passwordInput.type === "password") {
        passwordInput.type = "text";
        toggleIcon.classList.remove("fa-eye");
        toggleIcon.classList.add("fa-eye-slash");
    } else {
        passwordInput.type = "password";
        toggleIcon.classList.remove("fa-eye-slash");
        toggleIcon.classList.add("fa-eye");
    }
}
// --- Admin Panel Live Search ---
function liveSearch() {
    let input = document.getElementById("searchInput");
    if (!input) return; 

    let filter = input.value.toLowerCase();
    let table = document.getElementById("appTable");
    let tr = table.getElementsByTagName("tr");

    for (let i = 1; i < tr.length; i++) {
        let rowData = tr[i].innerText.toLowerCase();
        
        if (rowData.includes(filter)) {
            tr[i].style.display = ""; // Show row
        } else {
            tr[i].style.display = "none"; // Hide row
        }
    }
}
document.addEventListener('DOMContentLoaded', () => {
    if(document.getElementById('step-1')) {
        showStep(currentStep);
    }
});
