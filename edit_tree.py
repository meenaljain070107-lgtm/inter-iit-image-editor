import uuid

class EditNode:
    def __init__(self, image_path, description="Original Image", operation="none", parent=None):
        self.id = uuid.uuid4().hex[:6]     # Unique ID for the Time Machine
        self.image_path = image_path       # Where the image is saved
        self.description = description     # What the user typed!
        self.operation = operation         # The math operation used
        self.parent = parent               # Link to the past
        self.children = []                 # Links to the future

class EditTree:
    def __init__(self, initial_image_path):
        # When an image is uploaded, create the very first node
        self.root = EditNode(initial_image_path, description="Original Upload")
        self.current_node = self.root

    def add_edit(self, image_path, description, operation):
        # Create a new branch
        new_node = EditNode(image_path, description, operation, parent=self.current_node)
        
        # Link it to the current node
        self.current_node.children.append(new_node)
        
        # Move the active pointer to this new image
        self.current_node = new_node