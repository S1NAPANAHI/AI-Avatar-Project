import os
import textwrap

# Create the main project directory structure
def create_directory_structure():
    directories = [
        "animated-avatar-project",
        "animated-avatar-project/data/raw/uploaded_images",
        "animated-avatar-project/data/processed",
        "animated-avatar-project/data/generated_avatars",
        "animated-avatar-project/models/checkpoints",
        "animated-avatar-project/models/trained",
        "animated-avatar-project/models/scripts",
        "animated-avatar-project/src/preprocessing",
        "animated-avatar-project/src/avatar_generation",
        "animated-avatar-project/src/animation",
        "animated-avatar-project/src/webapp/api",
        "animated-avatar-project/src/webapp/frontend/src/components",
        "animated-avatar-project/src/webapp/frontend/public",
        "animated-avatar-project/src/utils",
        "animated-avatar-project/scripts",
        "animated-avatar-project/tests",
        "animated-avatar-project/docs"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")

create_directory_structure()