# CYBER-PASS SECURITY SUITE 💻

## Deterministic & Secure Password Generation Tool

The **Cyber-Pass Security Suite** is a standalone, cross-platform desktop application built with **Python** and **Tkinter** for users who prioritize security and self-reliance over cloud-based password management. It operates on the principle of **Deterministic Password Generation**, meaning your passwords are never stored, only securely regenerated on demand using cryptographic hashing.

The application features a dark, retro-futuristic **"Hacker Theme" UI**, enhanced with a custom **Matrix rain animation** and dynamic typing effects, providing a unique and engaging user experience.

-----

## 🛡️ Core Features

### 1\. Deterministic Password Generation (The Security Engine)

This is the central feature, allowing you to generate a secure, unique, and **reproducible** password for every site using three core inputs. This process ensures that even if your computer is compromised, no password database is available to steal.

| Input Secret | Description | Security Role |
| :--- | :--- | :--- |
| **Master Key** | A secret passphrase you define once. | Used as the primary key for salt derivation. |
| **Base Password** | A consistent, easily remembered passphrase. | The main secret that gets cryptographically stretched. |
| **Platform Tag** | The website name (e.g., `Google.com`). | Canonicalized (e.g., to `google`) and used to generate a unique salt for that specific site. |

#### **Cryptography in Action**

1.  **Unique Salt Generation:** The **Master Key** and the normalized **Platform Tag** are processed using **HMAC-SHA256**. This creates a secure, 16-byte salt that is **unique to the combination** of your master key and the site.
2.  **Key Derivation:** The unique salt and the **Base Password** are fed into the **Argon2id hashing algorithm** (the Password Hashing Competition winner). Argon2 is configured with high **time and memory costs** (e.g., time cost=3, memory cost=65536) to maximize resistance against offline brute-force and dictionary attacks.
3.  **Final Password Output:** The resulting binary hash is **Base64-URL-encoded** and truncated to the desired length (default 20 characters). The output is automatically enforced to contain at least one uppercase, lowercase, digit, and symbol character for compatibility and strength.

### 2\. Password Analysis & Randomizer

  * **Real-time Strength Check:** Instantly analyzes any input password against five complexity factors (length $\ge$ 8, lowercase, uppercase, digit, symbol) and provides a clear **Weak, Medium, or Strong** rating.
  * **High-Entropy Randomizer:** Generates secure, random passwords for one-off use or new accounts using a cryptographically strong random source (`random.SystemRandom`).

### 3\. "Hacker Theme" UI

  * **Aesthetic:** Achieves a command-line interface (CLI) aesthetic using deep customization of Tkinter/ttk widgets.
  * **Visual Feedback:** Features dynamic elements like the continuous green/cyan **Matrix Rain** background effect and animated typing for titles and status readouts.

-----

## ⚙️ Setup and Run Instructions

This application requires Python 3 and runs locally.

### Prerequisites

You must have **Python 3.x** installed on your operating system (Windows, macOS, or Linux).

### Requirements

The following dependencies are required. You can use the provided `requirements.txt` file (if you create one) to install them.

| Library | Purpose |
| :--- | :--- |
| **`argon2-cffi`** | Provides the Argon2id key derivation function. |
| **`pyperclip`** | Manages cross-platform copying of generated passwords to the clipboard. |

### Installation Steps

1.  **Clone the Repository:**
    Open your terminal or command prompt and run:

    ```bash
    git clone [Your GitHub Repository URL here]
    cd cyber-pass-security-suite
    ```

2.  **Install Dependencies:**
    It is highly recommended to use a virtual environment.

    ```bash
    # (Optional) Create and activate virtual environment
    python -m venv venv
    source venv/bin/activate  # macOS/Linux
    .\venv\Scripts\activate   # Windows

    # Install the required libraries
    pip install argon2-cffi pyperclip 
    ```

    *Note: If you create a `requirements.txt` file containing only `argon2-cffi` and `pyperclip`, you can simply run `pip install -r requirements.txt`.*

3.  **Run the Application:**
    Launch the GUI by executing the Python script.
