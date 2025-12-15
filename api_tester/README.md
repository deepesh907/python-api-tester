# 🚀 Python API Testing Tool

A minimal, cross-platform desktop application built with Python to quickly test and debug RESTful APIs, similar in functionality to Postman or Insomnia.

This tool allows developers to send HTTP requests (GET, POST, PUT, DELETE) and clearly view the response, status codes, and headers, simplifying the API integration and debugging process.

---

## ✨ Features

* **GUI Interface:** Simple, clean UI built with Python's built-in Tkinter library.
* **Full CRUD Support:** Supports all major HTTP methods: `GET`, `POST`, `PUT`, `DELETE`.
* **Structured Input:** Dedicated fields for **URL**, **Method**, **Headers (JSON)**, and **Body (JSON/Text)**.
* **Detailed Response:** Displays **Status Code, Elapsed Time, Response Headers**, and automatically formats the **Response Body (JSON)**.
* **History Management:** Saves the last 10 successful requests locally for quick retesting.
* **Export:** Option to export the response body to a JSON file.
* **Standalone Executable:** Can be packaged into a single `.exe` file for distribution without requiring a Python environment.

---

## 🛠️ Installation and Setup

### Prerequisites

You need Python 3.x installed on your system.

### 1. Clone the Repository

```bash
git clone [https://github.com/YourUsername/api-testing-tool.git](https://github.com/YourUsername/api-testing-tool.git)
cd api-testing-tool