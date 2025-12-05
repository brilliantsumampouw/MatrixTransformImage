import streamlit as st
import numpy as np
from PIL import Image

# Custom CSS for blue theme
st.markdown("""
<style>
    .stButton>button {
        background-color: #007BFF;
        color: white;
        border: none;
        padding: 10px 20px;
        text-align: center;
        text-decoration: none;
        display: inline-block;
        font-size: 16px;
        margin: 4px 2px;
        cursor: pointer;
        border-radius: 4px;
    }
    h1, h2, h3 {
        color: #007BFF;
    }
</style>
""", unsafe_allow_html=True)

# Function to get transformation matrix
def get_transformation_matrix(transformation_type, **params):
    if transformation_type == "Translation":
        tx = params.get('tx', 0)
        ty = params.get('ty', 0)
        matrix = np.array([[1, 0, tx], [0, 1, ty], [0, 0, 1]], dtype=np.float32)
    elif transformation_type == "Scaling":
        sx = params.get('sx', 1.0)
        sy = params.get('sy', 1.0)
        matrix = np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], dtype=np.float32)
    elif transformation_type == "Rotation":
        angle = params.get('angle', 0)
        theta = np.radians(angle)
        cos_theta = np.cos(theta)
        sin_theta = np.sin(theta)
        matrix = np.array([[cos_theta, -sin_theta, 0], [sin_theta, cos_theta, 0], [0, 0, 1]], dtype=np.float32)
    elif transformation_type == "Shearing":
        kx = params.get('kx', 0.0)
        ky = params.get('ky', 0.0)
        matrix = np.array([[1, kx, 0], [ky, 1, 0], [0, 0, 1]], dtype=np.float32)
    elif transformation_type == "Reflection":
        axis = params.get('axis', 'X-axis')
        if axis == 'X-axis':
            matrix = np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=np.float32)
        elif axis == 'Y-axis':
            matrix = np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=np.float32)
        elif axis == 'Both':
            matrix = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=np.float32)
    return matrix

# Function to apply transformation using PIL
def apply_transformation(image, matrix):
    cols, rows = image.size  # PIL size is (width, height)
    # Use a larger canvas to avoid cutting off (2x size)
    output_size = (cols * 2, rows * 2)
    # Extract 6-tuple for PIL: (a, b, c, d, e, f) from [[a,b,c],[d,e,f]]
    a, b, c = matrix[0]
    d, e, f = matrix[1]
    transformed = image.transform(output_size, Image.AFFINE, (a, b, c, d, e, f), resample=Image.BILINEAR)
    return transformed

# Function to format matrix for LaTeX
def matrix_to_latex(matrix):
    return r"\begin{pmatrix}" + r" \\ ".join([" & ".join([f"{val:.2f}" for val in row]) for row in matrix]) + r"\end{pmatrix}"

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = 'welcome'

# Welcome Page
if st.session_state.page == 'welcome':
    st.title("Welcome to Matrix Transformations on Images")
    st.markdown("""
    ### Discover the Power of Matrix Math in Image Processing!
    
    Matrix transformations are the backbone of computer graphics and image manipulation. 
    From translating scenes to rotating objects, these mathematical operations allow us to 
    alter images in precise and creative ways. Dive into the world of affine transformations 
    and see how simple matrices can reshape your visuals!
    
    Click below to explore the application and apply transformations to your own images.
    """)
    if st.button("Go to Application"):
        st.session_state.page = 'app'
        st.rerun()

# App Page
elif st.session_state.page == 'app':
    st.title("Matrix Transformations on Images")
    
    # Image Upload
    uploaded_file = st.file_uploader("Upload an image (PNG, JPG, JPEG)", type=["png", "jpg", "jpeg"])
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
    else:
        st.info("No image uploaded. Please upload an image to proceed.")
        image = None
    
    # Sidebar for Transformation Settings
    st.sidebar.header("Transformation Settings")
    transformation_type = st.sidebar.selectbox("Select Transformation", ["Translation", "Scaling", "Rotation", "Shearing", "Reflection"])
    
    params = {}
    if transformation_type == "Translation":
        params['tx'] = st.sidebar.slider("Shift X", -200, 200, 0)
        params['ty'] = st.sidebar.slider("Shift Y", -200, 200, 0)
    elif transformation_type == "Scaling":
        params['sx'] = st.sidebar.slider("Scale X", 0.1, 3.0, 1.0, 0.1)
        params['sy'] = st.sidebar.slider("Scale Y", 0.1, 3.0, 1.0, 0.1)
    elif transformation_type == "Rotation":
        params['angle'] = st.sidebar.slider("Angle (degrees)", 0, 360, 0)
    elif transformation_type == "Shearing":
        params['kx'] = st.sidebar.slider("Shear X", -1.0, 1.0, 0.0, 0.1)
        params['ky'] = st.sidebar.slider("Shear Y", -1.0, 1.0, 0.0, 0.1)
    elif transformation_type == "Reflection":
        params['axis'] = st.sidebar.selectbox("Reflect over", ["X-axis", "Y-axis", "Both"])
    
    # Get matrix and display
    matrix = get_transformation_matrix(transformation_type, **params)
    st.sidebar.markdown("### Current Transformation Matrix")
    st.sidebar.latex(matrix_to_latex(matrix))
    
    # Display Images
    if image is not None:
        transformed_image = apply_transformation(image, matrix)
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Original Image")
            st.image(image, use_column_width=True)
        with col2:
            st.subheader("Transformed Image")
            st.image(transformed_image, use_column_width=True)
    else:
        st.write("Upload an image to see the transformations.")
