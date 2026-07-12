import { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { setField } from '../store/interactionSlice';

export default function MaterialsSection() {
  const dispatch = useDispatch();
  const materialsShared = useSelector((s) => s.interaction.materialsShared);
  const samplesDistributed = useSelector((s) => s.interaction.samplesDistributed);
  const aiFilledFields = useSelector((s) => s.interaction.aiFilledFields);

  const [matInput, setMatInput] = useState('');
  const [sampleInput, setSampleInput] = useState('');
  const [showMatInput, setShowMatInput] = useState(false);
  const [showSampleInput, setShowSampleInput] = useState(false);

  const addMaterial = () => {
    const val = matInput.trim();
    if (!val) return;
    dispatch(setField({ field: 'materialsShared', value: [...materialsShared, val] }));
    setMatInput('');
    setShowMatInput(false);
  };

  const removeMaterial = (idx) => {
    dispatch(setField({ field: 'materialsShared', value: materialsShared.filter((_, i) => i !== idx) }));
  };

  const addSample = () => {
    const val = sampleInput.trim();
    if (!val) return;
    dispatch(setField({ field: 'samplesDistributed', value: [...samplesDistributed, val] }));
    setSampleInput('');
    setShowSampleInput(false);
  };

  const removeSample = (idx) => {
    dispatch(setField({ field: 'samplesDistributed', value: samplesDistributed.filter((_, i) => i !== idx) }));
  };

  const isMatFilled = aiFilledFields.includes('materialsShared');
  const isSampleFilled = aiFilledFields.includes('samplesDistributed');

  return (
    <div className="form-group">
      <div className="form-label">Materials Shared / Samples Distributed</div>
      <div className={`materials-section ${isMatFilled || isSampleFilled ? 'ai-filled' : ''}`}>
        {/* Materials Shared */}
        <div className="materials-row">
          <div>
            <div className="materials-label">Materials Shared</div>
            {materialsShared.length === 0 && !showMatInput && (
              <div className="materials-empty">No materials added.</div>
            )}
            {materialsShared.length > 0 && (
              <div className="materials-list">
                {materialsShared.map((m, i) => (
                  <span key={i} className="material-tag">
                    {m}
                    <button className="remove-tag" onClick={() => removeMaterial(i)}>×</button>
                  </span>
                ))}
              </div>
            )}
            {showMatInput && (
              <div style={{ display: 'flex', gap: 6, marginTop: 8 }}>
                <input
                  className="form-input"
                  style={{ maxWidth: 220 }}
                  placeholder="e.g., OncoBoost Brochure"
                  value={matInput}
                  onChange={(e) => setMatInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && addMaterial()}
                  autoFocus
                />
                <button className="btn-outline-sm" onClick={addMaterial}>Add</button>
                <button className="btn-outline-sm" onClick={() => setShowMatInput(false)}>Cancel</button>
              </div>
            )}
          </div>
          <button
            id="search-add-materials-btn"
            className="btn-outline-sm"
            onClick={() => setShowMatInput(true)}
          >
            🔍 Search/Add
          </button>
        </div>

        {/* Samples Distributed */}
        <div className="materials-row">
          <div>
            <div className="materials-label">Samples Distributed</div>
            {samplesDistributed.length === 0 && !showSampleInput && (
              <div className="materials-empty">No samples added.</div>
            )}
            {samplesDistributed.length > 0 && (
              <div className="materials-list">
                {samplesDistributed.map((s, i) => (
                  <span key={i} className="material-tag" style={{ background: '#F0FDF4', color: '#16A34A' }}>
                    {s}
                    <button className="remove-tag" style={{ color: '#16A34A' }} onClick={() => removeSample(i)}>×</button>
                  </span>
                ))}
              </div>
            )}
            {showSampleInput && (
              <div style={{ display: 'flex', gap: 6, marginTop: 8 }}>
                <input
                  className="form-input"
                  style={{ maxWidth: 220 }}
                  placeholder="e.g., OncoBoost 10mg"
                  value={sampleInput}
                  onChange={(e) => setSampleInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && addSample()}
                  autoFocus
                />
                <button className="btn-outline-sm" onClick={addSample}>Add</button>
                <button className="btn-outline-sm" onClick={() => setShowSampleInput(false)}>Cancel</button>
              </div>
            )}
          </div>
          <button
            id="add-sample-btn"
            className="btn-outline-sm"
            onClick={() => setShowSampleInput(true)}
          >
            🧪 Add Sample
          </button>
        </div>
      </div>
    </div>
  );
}
