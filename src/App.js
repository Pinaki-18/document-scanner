import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import toast, { Toaster } from 'react-hot-toast';

function App() {
  const [filename, setFilename] = useState('');
  const [original, setOriginal] = useState('');
  const [processed, setProcessed] = useState('');
  const [mode, setMode] = useState('grayscale');

  const uploadFile = async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch('http://127.0.0.1:8000/upload', {
      method: 'POST',
      body: formData,
    });

    const data = await response.json();
    toast.success(data.message);
    setFilename(data.filename);
    setOriginal(URL.createObjectURL(file));
  };

  const processImage = async () => {
    if (!filename) return;
    setProcessed(`http://127.0.0.1:8000/${mode}/${filename}`);
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: (acceptedFiles) => {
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

      {filename && (
        <div style={{ marginTop: '20px' }}>
          <select value={mode} onChange={(e) => setMode(e.target.value)} style={{ marginRight: '10px', padding: '8px' }}>
            <option value="grayscale">Grayscale</option>
            <option value="deskew">Deskew</option>
            <option value="threshold">Threshold</option>
          </select>
          <button onClick={processImage} style={{ padding: '8px 16px' }}>Process Image</button>
        </div>
      )}

      {original && processed && (
        <div style={{ display: 'flex', gap: '20px', marginTop: '30px' }}>
          <div>
            <h3>Original</h3>
            <img src={original} alt="original" style={{ width: '400px' }} />
          </div>
          <div>
            <h3>Processed</h3>
            <img src={processed} alt="processed" style={{ width: '400px' }} />
          </div>
        </div>
      )}
    </div>
  );
}

export default App;