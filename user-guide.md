# AI-Powered Document Classification POC

## Table of Contents
- [Overview](#overview)
- [System Requirements](#system-requirements)
- [Quick Start Guide](#quick-start-guide)
- [Detailed Setup Instructions](#detailed-setup-instructions)
- [Usage Instructions](#usage-instructions)
- [Configuration & Customization](#configuration--customization)
- [Troubleshooting Guide](#troubleshooting-guide)
- [Best Practices](#best-practices)
- [Support & Resources](#support--resources)

---

## Overview

This Proof of Concept (POC) demonstrates an intelligent document classification system that leverages Large Language Models (LLM) to automatically categorize PDF documents. The system provides comprehensive analysis including:

- **Automated Classification**: Super categories and sub-categories
- **Intelligent Reasoning**: Explanation for classification decisions  
- **Confidence Scoring**: Reliability assessment of classifications
- **Flexible Categories**: Easily configurable classification taxonomy
- **Export Functionality**: Excel-based reporting and data export

---

## Quick Start Guide

### For Experienced Users

```bash
# 1. Clone/download the project
# 2. Create .env file with your API key
echo "GOOGLE_API_KEY=your_api_key_here" > .env

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add PDF files to documents/ folder
# 5. Run classification
python main.py

# 6. Export results (optional)
python convert_to_excel.py
```

### First-Time Setup Checklist

- [ ] Python 3.10+ installed
- [ ] Google API key obtained
- [ ] Dependencies installed
- [ ] PDF documents ready
- [ ] Configuration reviewed

---

## Detailed Setup Instructions

### Step 1: Python Installation

#### Windows Setup
```bash
# Download and install Python 3.10+ from python.org
# ✓ Check "Add Python to PATH" during installation
# Verify installation
python --version
```

#### macOS Setup

**Option A: Using Homebrew (Recommended)**
```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python

# Verify installation (should show 3.10+)
python3 --version
```

**Option B: Using pyenv (Advanced Users)**
```bash
# Install pyenv
brew install pyenv

# Install specific Python version
pyenv install 3.11.7
pyenv global 3.11.7

# Configure shell environment
echo 'export PATH="$HOME/.pyenv/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init -)"' >> ~/.zshrc
source ~/.zshrc
```

### Step 2: API Key Configuration

#### Obtaining Your API Key
1. Visit [Google AI Studio](https://aistudio.google.com)
2. Sign in with your Google account
3. Create a new API key
4. Copy the generated key securely

#### Setting Up Environment Variables

**Windows:**
```bash
# Create .env file in project root
echo GOOGLE_API_KEY=your_actual_api_key_here > .env
```

**macOS:**
```bash
# Navigate to project directory
cd /path/to/your/project

# Create .env file
touch .env

# Edit with your preferred editor
nano .env
# Add: GOOGLE_API_KEY=your_actual_api_key_here
```

**⚠️ Security Note:** Never commit your API key to version control. The `.env` file should be added to your `.gitignore`.

### Step 3: Dependency Installation

#### Standard Installation

**Windows:**
```bash
pip install -r requirements.txt
```

**macOS:**
```bash
pip3 install -r requirements.txt
```

#### Virtual Environment Setup (Recommended)

**Windows:**
```bash
# Create virtual environment
python -m venv venv

# Activate environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Deactivate when done
deactivate
```

**macOS:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Deactivate when done
deactivate
```

---

## Usage Instructions

### Basic Document Processing

#### Prepare Your Documents
1. Create a `documents/` folder in the project root
2. Place your PDF files in this folder
3. Ensure PDFs are not password-protected

#### Run Classification

**Windows:**
```bash
python main.py
```

**macOS:**
```bash
# Standard installation
python3 main.py

# Virtual environment
source venv/bin/activate
python main.py
```

#### Understanding the Output
The system will process each PDF and generate:
- **Classification Results**: Categories assigned to each document
- **Reasoning**: Explanation for each classification
- **Confidence Scores**: Reliability assessment (0-100%)
- **Processing Summary**: Overview of results

### Export Results to Excel

#### Generate Excel Report

**Windows:**
```bash
python convert_to_excel.py
```

**macOS:**
```bash
# Standard installation
python3 convert_to_excel.py

# Virtual environment
source venv/bin/activate
python convert_to_excel.py
```

#### Excel Report Contents
- **Document List**: All processed files
- **Classification Data**: Categories and sub-categories
- **Analysis Details**: Reasoning and confidence scores
- **Summary Statistics**: Processing overview

---

## System Architecture

### Project Structure
```
pdf-classification-poc/
├── main.py                 # Core classification engine
├── convert_to_excel.py     # Excel export utility
├── requirements.txt        # Python dependencies
├── cate.xlsx              # Category definitions
├── documents/             # Input PDF folder
├── results/               # Output files (auto-created)
├── .env                   # Environment variables
└── venv/                  # Virtual environment (optional)
```

### Processing Workflow

1. **Initialization**
   - Load category definitions from `cate.xlsx`
   - Validate API key and connection
   - Scan `documents/` folder for PDF files

2. **Document Processing**
   - Extract text from each PDF
   - Analyze content using LLM
   - Apply classification logic
   - Generate reasoning and confidence scores

3. **Result Generation**
   - Compile classification results
   - Create structured output
   - Save results for export

4. **Export Processing** (Optional)
   - Format data for Excel
   - Generate comprehensive report
   - Save to results folder

---

## Configuration & Customization

### Modifying Classification Categories

#### Understanding the Category File
The `cate.xlsx` file contains your classification taxonomy:
- **Super Categories**: High-level document types
- **Sub Categories**: Detailed classifications
- **Descriptions**: Category definitions and examples

#### Customization Process
1. **Backup**: Create a copy of your current `cate.xlsx`
2. **Edit**: Open `cate.xlsx` in Excel or similar application
3. **Modify**: Update categories according to your needs
4. **Save**: Ensure file remains in Excel format
5. **Test**: Run classification to verify changes

#### Best Practices for Categories
- Use clear, descriptive category names
- Avoid overlapping category definitions
- Include examples in descriptions
- Maintain hierarchical consistency
- Test with sample documents

---

## Troubleshooting Guide

### Installation Issues

#### Python-Related Problems

**Issue**: `'python' is not recognized`
- **Windows Solution**: Reinstall Python with "Add to PATH" option
- **macOS Solution**: Use `python3` command instead

**Issue**: Version incompatibility
- **Solution**: Ensure Python 3.10+ is installed
- **Verification**: Run `python --version` or `python3 --version`

**Issue**: Permission denied during installation
- **Windows Solution**: Run Command Prompt as Administrator
- **macOS Solution**: Use `pip3 install --user` or virtual environment

#### Dependency Installation Problems

**Issue**: `ModuleNotFoundError`
- **Solution**: Reinstall requirements: `pip install -r requirements.txt`
- **Alternative**: Use virtual environment for isolation

**Issue**: SSL certificate errors (macOS)
- **Solution**: Update certificates: `pip3 install --upgrade certifi`

**Issue**: Compilation errors (macOS)
- **Solution**: Install Xcode Command Line Tools: `xcode-select --install`

### Runtime Issues

#### API and Authentication

**Issue**: API authentication failed
- **Check**: Verify `GOOGLE_API_KEY` in `.env` file
- **Obtain**: Get new key at [Google AI Studio](https://aistudio.google.com)
- **Format**: Ensure no extra spaces or quotes in key

**Issue**: API quota exceeded
- **Solution**: Check your API usage limits
- **Alternative**: Wait for quota reset or upgrade plan

#### Document Processing

**Issue**: No documents processed
- **Check**: Verify PDF files are in `documents/` folder
- **Verify**: Ensure PDFs are not corrupted or password-protected
- **Test**: Try with a single, simple PDF file

**Issue**: PDF parsing errors
- **Solution**: Ensure PDFs contain readable text (not image-only)
- **Alternative**: Convert image-based PDFs to text-searchable format

#### Export Problems

**Issue**: Excel export fails
- **Prerequisites**: Run `main.py` successfully first
- **Check**: Verify classification results were generated
- **Permissions**: Ensure write access to project directory

---

## Best Practices

### System Setup and Maintenance

#### For Windows Users
- **Virtual Environments**: Use to avoid package conflicts
- **Regular Updates**: Keep Python and packages current
- **Administrator Rights**: Use when necessary for installations
- **PowerShell Configuration**: Set appropriate execution policies

#### For macOS Users
- **Command Consistency**: Use `python3` and `pip3` explicitly
- **Homebrew Maintenance**: Keep packages updated
- **Virtual Environments**: Highly recommended for project isolation
- **System Python**: Avoid modifying system Python installation

#### Universal Best Practices
- **API Security**: Never expose or commit API keys
- **Data Backup**: Regularly backup category configurations
- **Testing**: Validate changes with sample documents
- **Documentation**: Keep track of configuration changes

### Operational Guidelines

#### Document Preparation
- **File Quality**: Ensure PDFs are high-quality and text-searchable
- **Organization**: Use clear, descriptive filenames
- **Batch Size**: Process documents in manageable batches
- **Backup**: Keep original documents safe

#### Performance Optimization
- **Virtual Environments**: Use for better performance isolation
- **System Resources**: Monitor CPU and memory usage
- **Network**: Ensure stable internet connection for API calls
- **Processing**: Allow adequate time for large document batches

---

## API Endpoints

The system provides REST API endpoints for processing PDF documents programmatically.

### Base URL
```
http://localhost:5009
```

### Health Check
**GET** `/health`
- **Purpose**: Check if the API is running
- **Response**: `{"status": "healthy", "message": "PDF Processing API is running"}`

### Process Multiple PDFs from Folder
**POST** `/process-pdfs`
- **Purpose**: Process all PDF files in a specified folder
- **Request Body**:
```json
{
  "documents_folder": "test_documents",
  "mode": "Extractor",
  "user_prompt": "extract the data from the document as json format"
}
```
- **Parameters**:
  - `documents_folder` (optional): Folder path containing PDF files (default: "test_documents")
  - `mode` (optional): "Classifier" or "Extractor" (default: "Extractor")
  - `user_prompt` (optional): Custom prompt for processing

### Process Single PDF from URL
**POST** `/process-single-pdf`
- **Purpose**: Process a single PDF file from a URL link
- **Request Body**:
```json
{
  "pdf_url": "https://example.com/document.pdf",
  "mode": "Extractor",
  "user_prompt": "extract the data from the document as json format"
}
```
- **Parameters**:
  - `pdf_url` (required): URL to the PDF file
  - `mode` (optional): "Classifier" or "Extractor" (default: "Extractor")
  - `user_prompt` (optional): Custom prompt for processing

### Upload and Process PDFs
**POST** `/upload-and-process`
- **Purpose**: Upload PDF files and process them
- **Request**: Multipart form data
- **Parameters**:
  - `files` (required): PDF files to upload
  - `mode` (optional): "Classifier" or "Extractor" (default: "Extractor")
  - `user_prompt` (optional): Custom prompt for processing

### Check Gmail
**GET** `/check-mail`
- **Purpose**: Check Gmail emails and download attachments
- **Query Parameters**:
  - `max_results` (optional): Maximum number of emails to check (default: 10, max: 100)
  - `query` (optional): Gmail search query
  - `credentials_file` (optional): Path to credentials file (default: "credentials.json")

### Response Format
All endpoints return JSON responses with the following structure:
```json
{
  "processing_summary": {
    "total_files": 1,
    "successfully_processed": 1,
    "failed_processing": 0,
    "processed_at": "2024-01-01T12:00:00",
    "mode": "Extractor",
    "source_folder": "/path/to/folder"
  },
  "results": [
    {
      "source_file": "document.pdf",
      "file_path": "/path/to/document.pdf",
      "processed_at": "2024-01-01T12:00:00",
      "classification": {
        // Classification or extraction results
      }
    }
  ],
  "output_file": "/path/to/results.json"
}
```

### Error Responses
All endpoints return error responses in the following format:
```json
{
  "error": "Error description"
}
```

### Example Usage

#### Using curl to process a single PDF from URL:
```bash
curl -X POST http://localhost:5009/process-single-pdf \
  -H "Content-Type: application/json" \
  -d '{
    "pdf_url": "https://example.com/document.pdf",
    "mode": "Extractor",
    "user_prompt": "Extract name, email, and phone number from this document"
  }'
```

#### Using curl to process multiple PDFs from folder:
```bash
curl -X POST http://localhost:5009/process-pdfs \
  -H "Content-Type: application/json" \
  -d '{
    "documents_folder": "test_documents",
    "mode": "Classifier",
    "user_prompt": "Classify this document into appropriate categories"
  }'
```

---

## Support & Resources

### Getting Help

#### Self-Service Resources
1. **Check Prerequisites**: Verify all system requirements
2. **Review Troubleshooting**: Common issues and solutions above
3. **Test Configuration**: Validate setup with sample documents
4. **Check Logs**: Review error messages for specific issues

#### Documentation and References
- **Google AI Studio**: [https://aistudio.google.com](https://aistudio.google.com)
- **Python Documentation**: [https://docs.python.org](https://docs.python.org)
- **Virtual Environments**: [Python venv Guide](https://docs.python.org/3/tutorial/venv.html)

### System Information

#### Version Compatibility
- **Python**: 3.10+ required, 3.11+ recommended
- **Operating Systems**: Windows 10+, macOS 10.14+
- **Dependencies**: See `requirements.txt` for specific versions

#### Performance Expectations
- **Processing Speed**: 1-3 documents per minute (varies by size)
- **Memory Usage**: 200-500MB typical operation
- **Network**: Moderate API usage per document
- **Storage**: Minimal local storage requirements

### Important Notes

- **Sequential Processing**: Documents are processed one at a time
- **Quality Dependency**: Results depend on PDF text quality and clarity
- **Category Updates**: Changes to categories require system restart
- **API Limits**: Monitor usage to avoid quota issues
- **Security**: Always protect API keys and sensitive documents 