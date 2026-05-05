import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import toast, { Toaster } from 'react-hot-toast';

const GROQ_API_KEY = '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';

function App() {
  const [filename, setFilename] = useState('');
  const [original, setOriginal] = useState('');
  const [processed, setProcessed] = useState('');
  const [mode, setMode] = useState('grayscale');
  const [formData, setFormData] = useState(null);
  const [loading, setLoading] = useState(false);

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

  const extractData = async () => {
    if (!filename) return;
    setLoading(true);
    try {
      const response = await fetch(`http://127.0.0.1:8000/refine-text/${filename}?api_key=${GROQ_API_KEY}`);
      const data = await response.json();
      const cleaned = data.refined_data.replace(/```json|```/g, '').trim();
      setFormData(JSON.parse(cleaned));
      toast.success('Data extracted successfully!');
    } catch {
      toast.error('Failed to extract data!');
    }
    setLoading(false);
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: (acceptedFiles) => uploadFile(acceptedFiles[0])
  });

  return (
    <div style={{ padding: '40px', maxWidth: '900px', margin: '0 auto' }}>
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
        <div style={{ marginTop: '20px', display: 'flex', gap: '10px' }}>
          <select value={mode} onChange={(e) => setMode(e.target.value)} style={{ padding: '8px' }}>
            <option value="grayscale">Grayscale</option>
            <option value="deskew">Deskew</option>
            <option value="threshold">Threshold</option>
          </select>
          <button onClick={processImage} style={{ padding: '8px 16px' }}>Process Image</button>
          <button onClick={extractData} style={{ padding: '8px 16px', background: '#4CAF50', color: 'white', border: 'none', cursor: 'pointer' }}>
            {loading ? 'Extracting...' : 'Extract Data'}
          </button>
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

      {formData && (
        <div style={{ marginTop: '30px' }}>
          <h2>Extracted Information</h2>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px' }}>
            {Object.entries(formData).map(([key, value]) => (
              <div key={key}>
                <label style={{ fontWeight: 'bold', textTransform: 'capitalize' }}>{key.replace('_', ' ')}</label>
                <input
                  type="text"
                  value={value || ''}
                  onChange={(e) => setFormData({ ...formData, [key]: e.target.value })}
                  style={{ width: '100%', padding: '8px', marginTop: '4px', boxSizing: 'border-box' }}
                />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;