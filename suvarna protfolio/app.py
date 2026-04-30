# app.py
from flask import Flask, render_template, jsonify, request, abort
from pymongo import MongoClient
from bson import ObjectId
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# MongoDB Configuration
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
DATABASE_NAME = os.getenv('DATABASE_NAME', 'suvarna_portfolio')

# Initialize MongoDB client
try:
    client = MongoClient(MONGODB_URI)
    db = client[DATABASE_NAME]
    # Test connection
    client.admin.command('ping')
    print(f"✅ Connected to MongoDB at {MONGODB_URI}")
except Exception as e:
    print(f"⚠️ MongoDB connection error: {e}")
    print("Using fallback in-memory data")
    db = None

# Default portfolio data (fallback if MongoDB is unavailable)
DEFAULT_PORTFOLIO_DATA = {
    "name": "C. Suvarna",
    "email": "suvarnachagamreddy@gmail.com",
    "phone": "9705160148",
    "linkedin": "https://linkedin.com/in/suvarna-c",
    "github": "https://github.com/suvarna-c",
    "profile_summary": "A motivated and dedicated individual currently pursuing a B.Tech degree in the first year at GITAMW. Proficient in C language, Data Structures, and Prompt Engineering. With hands-on experience in C programming, I am focused on developing a wide range of technical skills. Passionate about problem-solving, innovation, and continuous learning.",
    "education": [
        {"degree": "B.Tech (Currently Pursuing)", "institution": "GITAMW", "year": "2024-2028"},
        {"degree": "Intermediate (12th)", "institution": "KGBV Duvvur", "percentage": "95%", "year": "2022-2024"},
        {"degree": "10th Standard", "institution": "KGBV B. Mattam", "percentage": "80%", "year": "2022"}
    ],
    "skills": ["C Language", "Data Structures", "Prompt Engineering", "Python", "Flask", "MongoDB"],
    "projects": [
        {
            "name": "Personal Portfolio Website",
            "description": "A personal portfolio website to showcase my skills, projects, and certifications, highlighting my proficiency in C and Data Structures.",
            "technologies": ["Flask", "MongoDB", "HTML/CSS", "JavaScript"],
            "link": "#"
        }
    ],
    "experience": [
        {
            "role": "C Language Programmer",
            "description": "Hands-on experience in C language programming, focusing on data structures and algorithm implementation.",
            "duration": "2024 - Present"
        }
    ],
    "certifications": ["Code Buster Certification", "PPT Presentation Certification"],
    "soft_skills": ["Leadership qualities", "Effective communication skills", "Strong problem-solving ability"],
    "hobbies": ["Drawing", "Reading Books"],
    "social_links": {
        "linkedin": "https://linkedin.com/in/suvarna-c",
        "github": "https://github.com/suvarna-c"
    }
}

# Helper function to get portfolio data from MongoDB
def get_portfolio_data():
    """Fetch portfolio data from MongoDB or return default data"""
    if db is not None:
        try:
            # Check if data exists in 'portfolio' collection
            portfolio_collection = db['portfolio']
            data = portfolio_collection.find_one({"_id": "main_profile"})
            
            if data:
                # Remove MongoDB _id for JSON serialization
                if '_id' in data:
                    data['_id'] = str(data['_id'])
                return data
            else:
                # Insert default data if collection is empty
                default_data = DEFAULT_PORTFOLIO_DATA.copy()
                default_data['_id'] = "main_profile"
                default_data['created_at'] = datetime.now()
                default_data['updated_at'] = datetime.now()
                portfolio_collection.insert_one(default_data)
                return DEFAULT_PORTFOLIO_DATA
        except Exception as e:
            print(f"Error fetching from MongoDB: {e}")
            return DEFAULT_PORTFOLIO_DATA
    return DEFAULT_PORTFOLIO_DATA

# Helper function to update portfolio data in MongoDB
def update_portfolio_data(data):
    """Update portfolio data in MongoDB"""
    if db is not None:
        try:
            portfolio_collection = db['portfolio']
            data['updated_at'] = datetime.now()
            result = portfolio_collection.update_one(
                {"_id": "main_profile"},
                {"$set": data},
                upsert=True
            )
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating MongoDB: {e}")
            return False
    return False

# Routes
@app.route('/')
def home():
    """Render the portfolio homepage"""
    return render_template('index.html')

@app.route('/api/resume-data')
def get_resume_data():
    """API endpoint to get portfolio data as JSON"""
    data = get_portfolio_data()
    return jsonify(data)

@app.route('/api/resume-data', methods=['POST'])
def update_resume_data():
    """API endpoint to update portfolio data (admin feature)"""
    try:
        new_data = request.json
        if update_portfolio_data(new_data):
            return jsonify({"status": "success", "message": "Portfolio updated successfully"}), 200
        else:
            return jsonify({"status": "error", "message": "Failed to update portfolio"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/contact', methods=['POST'])
def handle_contact():
    """API endpoint to handle contact form submissions"""
    try:
        contact_data = request.json
        if db is not None:
            contacts_collection = db['contacts']
            contact_data['created_at'] = datetime.now()
            contacts_collection.insert_one(contact_data)
            return jsonify({"status": "success", "message": "Message sent successfully!"}), 200
        else:
            return jsonify({"status": "error", "message": "Database not available"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/health')
def health_check():
    """Health check endpoint for Render"""
    mongodb_status = "connected" if db is not None else "disconnected"
    return jsonify({
        "status": "healthy",
        "mongodb": mongodb_status,
        "timestamp": datetime.now().isoformat()
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=os.getenv('FLASK_DEBUG', 'False').lower() == 'true')