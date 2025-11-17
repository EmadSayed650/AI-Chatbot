from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import google.generativeai as genai
import json
import os
import fitz  # PyMuPDF library for PDF handling

# Initialize Gemini API
genai.configure(api_key=settings.GOOGLE_API_KEY)

# Global variable to store PDF content
pdf_content = ""

# Function to load PDF content from a file
def load_pdf_content():
    global pdf_content
    # Define the path to your PDF file
    # Replace 'your_document.pdf' with the actual name of your file
    pdf_file_path = os.path.join(settings.BASE_DIR, 'chatbot', 'pdfs', 'medical_recipes.pdf')

    if os.path.exists(pdf_file_path):
        try:
            doc = fitz.open(pdf_file_path)
            pdf_content = ""
            for page in doc:
                pdf_content += page.get_text()
            print("PDF content loaded successfully.")
        except Exception as e:
            print(f"An error occurred while loading the PDF: {str(e)}")
    else:
        print(f"PDF file not found at: {pdf_file_path}")

# Load the PDF content when the Django server starts
load_pdf_content()

@csrf_exempt
def chat_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message')

            # Check if PDF content was loaded successfully
            if not pdf_content:
                return JsonResponse({'reply': 'PDF content could not be loaded. Please check the file path and content.'})

            # Create a model instance
            model = genai.GenerativeModel(model_name='gemini-1.5-flash-latest')

            # Construct the prompt using the PDF content and the user's message
            full_prompt = f"Based on this text from the PDF: {pdf_content}\n\nAnswer the following question: {user_message}"
            
            # Send the complete prompt to the model
            response = model.generate_content(full_prompt)

            return JsonResponse({'reply': response.text})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Only POST allowed'}, status=405)

def home_view(request):
    return render(request, 'index.html')