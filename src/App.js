import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import toast, { Toaster } from 'react-hot-toast';

function App() {
  const [files, setFiles] = useState([]);

  const uploadFile = async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch('http://127.0.0.1:8000/upload', {
      method: 'POST',
      body: formData,
    });

    const data = await response.json();
    toast.success(data.message);
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: (acceptedFiles) => {
      setFiles(acceptedFiles);
      uploadFile(acceptedFiles[0]);
    }
  });

  return (
    <div style={{ padding: '40px' }}>
      <Toaster />
      <h1>Document Scanner</h1>
      <div {...getRootProps()} style={{
        border: '2px dashed gray',
        padding: '40px',
        textAlign: 'center',
        cursor: 'pointer',
        background: isDragActive ? '#f0f0f0' : 'white'
      }}>
        <input {...getInputProps()} />
        {isDragActive ? <p>Drop your file here...</p> : <p>Drag and drop a file here, or click to select</p>}
      </div>
      {files.length > 0 && (
        <div>
          <h3>Uploaded File:</h3>
          <p>{files[0].name}</p>
        </div>
      )}
    </div>
  );
}

export default App;