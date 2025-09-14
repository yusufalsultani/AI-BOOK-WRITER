import streamlit as st
import firebase_admin
import qrcode
import openai
from firebase_admin import credentials, auth
from firebase_admin import firestore
import json
import os

# Initialize Firebase Admin SDK using environment variables
firebase_cred_path = os.getenv("FIREBASE_CRED_PATH")
if not firebase_cred_path:
    raise ValueError("Environment variable FIREBASE_CRED_PATH is not set.")

cred = credentials.Certificate(firebase_cred_path)
firebase_admin.initialize_app(cred)

# Streamlit App Title and Theme
st.set_page_config(page_title="Seryes AI Writer", page_icon="📖", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for styling the app
st.markdown(
    """
    <style>
    body {
        background: linear-gradient(to right, #ff7e5f, #feb47b);
        color: white;
    }
    
    .navbar {
        display: flex;
        justify-content: flex-end;
        background-color: #1e1e1e;
        padding: 10px;
    }
    
    .navbar a {
        color: white;
        text-decoration: none;
        padding: 8px 15px;
        margin: 0 5px;
        border-radius: 5px;
        background-color: #444;
    }
    
    .navbar a:hover {
        background-color: #575757;
    }
    
    .card {
        background-color: #fff;
        border-radius: 10px;
        box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.1);
        padding: 20px;
        margin: 10px;
    }
    
    .signin-box {
        background-color: #f9f9f9;
        border-radius: 8px;
        padding: 30px;
        box-shadow: 0 0 15px rgba(0, 0, 0, 0.1);
        max-width: 400px;
        margin: 0 auto;
    }
    
    .signin-box input {
        width: 100%;
        padding: 10px;
        margin-bottom: 15px;
        border-radius: 5px;
        border: 1px solid #ddd;
    }
    
    .signin-box button {
        width: 100%;
        padding: 12px;
        background-color: #4CAF50;
        color: white;
        border: none;
        border-radius: 5px;
        cursor: pointer;
    }
    
    .footer {
        text-align: center;
        padding: 20px;
        background-color: #444;
        color: white;
        margin-top: 30px;
    }
    
    </style>
    """,
    unsafe_allow_html=True
)

# Sidebar for navigation
nav_option = st.sidebar.selectbox("Select Page", ["Generate Book", "Payment", "Sign In"])

# Home Page (Book Generation)
if nav_option == "Generate Book":
    st.title("📖 Seryes AI Writer")
    st.markdown("Welcome to Seryes AI Writer! Generate books, manage subscriptions, and create covers with AI.")

    # Book Generation Section
    st.subheader("📚 Generate Your Book")
    book_type = st.selectbox("Select Book Type", ["Fiction", "Non-Fiction"])
    topic = st.text_input("Enter the book topic:", "")
    chapters = st.number_input("Enter the number of chapters:", min_value=1, max_value=50, value=5, step=1)

    if st.button("Generate Book"):
        if topic.strip():
            with st.spinner("Generating book..."):
                try:
                    # Adjust the prompt based on book type
                    if book_type == "Fiction":
                        prompt = f"Write a detailed {book_type.lower()} book about '{topic}' with {chapters} chapters."
                    else:
                        prompt = f"Write a detailed {book_type.lower()} book about '{topic}' with {chapters} chapters. Include factual and informative content."

                    # Generate book content using OpenAI
                    response = openai.ChatCompletion.create(
                        model="gpt-3.5-turbo",
                        messages=[ 
                            {"role": "system", "content": "You are a helpful assistant."},
                            {"role": "user", "content": prompt}
                        ]
                    )
                    book_content = response['choices'][0]['message']['content'].strip()

                    # Limit to first 300 words
                    preview_content = ' '.join(book_content.split()[:300])

                    st.subheader("📚 Book Content (Preview)")
                    st.text_area("Generated Book (Preview)", preview_content, height=300)

                    st.warning("Subscribe to view the full book and access additional features.")

                except Exception as e:
                    st.error(f"Error generating book: {e}")
        else:
            st.error("Please enter a valid topic.")

# Payment Page (Monthly/Annual Subscription)
elif nav_option == "Payment":
    st.title("💳 Payment Page")
    st.markdown("Choose your subscription plan:")

    # Display payment options for Monthly and Annual subscriptions
    plan_option = st.selectbox("Choose your plan", ["Monthly - ₹49", "Yearly - ₹499"])

    upi_id_monthly = "9043648038@naviaxis"
    upi_id_annual = "9043648038@naviaxis"

    if plan_option == "Monthly - ₹49":
        st.subheader("Pay ₹49 for Monthly Subscription")
        qr_monthly = qrcode.make(f"upi://pay?pa={upi_id_monthly}&pn=SeryesAI&am=49&cu=INR")
        qr_monthly.save("upi_qr_monthly.png")
        st.image("upi_qr_monthly.png", caption="Scan to Pay Monthly", width=200)

    elif plan_option == "Yearly - ₹499":
        st.subheader("Pay ₹499 for Yearly Subscription")
        qr_annual = qrcode.make(f"upi://pay?pa={upi_id_annual}&pn=SeryesAI&am=499&cu=INR")
        qr_annual.save("upi_qr_annual.png")
        st.image("upi_qr_annual.png", caption="Scan to Pay Yearly", width=200)

# Sign In Page (Firebase Authentication)
elif nav_option == "Sign In":
    st.title("🔑 Sign In")
    st.markdown("Sign in to your account using Google.")

    # Frontend HTML/JS for Google Sign-In
    html_code = """
    <script src="https://www.gstatic.com/firebasejs/9.6.1/firebase-app.js"></script>
    <script src="https://www.gstatic.com/firebasejs/9.6.1/firebase-auth.js"></script>

    <script>
      const firebaseConfig = {
        apiKey: "AIzaSyA-K_V2fgAsUJnb8cearsgszr6bmxz4kls",
        authDomain: "seryes-aibookwriter.firebaseapp.com",
        projectId: "seryes-aibookwriter",
        storageBucket: "seryes-aibookwriter.appspot.com",
        messagingSenderId: "1033350786844",
        appId: "1:1033350786844:web:7f12da5114bd9ac01c14d9"
      };

      firebase.initializeApp(firebaseConfig);

      function signInWithGoogle() {
        const provider = new firebase.auth.GoogleAuthProvider();
        firebase.auth().signInWithPopup(provider)
          .then((result) => {
            const user = result.user;
            const token = result.credential.accessToken;
            window.localStorage.setItem("firebase_token", token);
            window.location.reload();
          })
          .catch((error) => {
            alert(error.message);
          });
      }

      function checkIfUserIsLoggedIn() {
        const token = window.localStorage.getItem("firebase_token");
        if (token) {
          window.location.reload();
        }
      }

      window.onload = checkIfUserIsLoggedIn;
    </script>

    <button onclick="signInWithGoogle()">Sign In with Google</button>
    """
    st.markdown(html_code, unsafe_allow_html=True)

    # Backend Verification (ID Token)
    token = st.text_input("Enter Firebase ID Token")

    if token:
        try:
            decoded_token = auth.verify_id_token(token)
            user_info = decoded_token
            st.success(f"Signed in as {user_info['name']} ({user_info['email']})")
        except Exception as e:
            st.error(f"Authentication failed: {e}")

# Footer
st.markdown("<div class='footer'>© 2024 Seryes AI Writer | All rights reserved.</div>", unsafe_allow_html=True)
