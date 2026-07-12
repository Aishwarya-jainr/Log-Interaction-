import { useEffect, useRef, useState, useCallback } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import {
  setField,
  setSaving,
  setSaveError,
  setSavedSuccessfully,
  setInteractionId,
  resetForm,
} from '../store/interactionSlice';
import { interactionAPI, hcpAPI } from '../services/api';
import SentimentSelector from './SentimentSelector';
import MaterialsSection from './MaterialsSection';
import FollowUpSuggestions from './FollowUpSuggestions';

const INTERACTION_TYPES = ['Meeting', 'Call', 'Email', 'Conference', 'CME', 'Advisory Board'];

export default function LogInteractionForm() {
  const dispatch = useDispatch();
  const form = useSelector((s) => s.interaction);
  const aiFilledFields = useSelector((s) => s.interaction.aiFilledFields);

  // HCP autocomplete
  const [hcpSuggestions, setHcpSuggestions] = useState([]);
  const [showHcpDropdown, setShowHcpDropdown] = useState(false);
  const hcpDebounceRef = useRef(null);
  const hcpWrapperRef = useRef(null);

  const isAiFilled = (field) => aiFilledFields.includes(field);

  // HCP search with debounce
  const handleHcpChange = (val) => {
    dispatch(setField({ field: 'hcpName', value: val }));
    clearTimeout(hcpDebounceRef.current);
    if (val.length >= 2) {
      hcpDebounceRef.current = setTimeout(async () => {
        try {
          const { data } = await hcpAPI.search(val);
          setHcpSuggestions(data);
          setShowHcpDropdown(data.length > 0);
        } catch {
          setHcpSuggestions([]);
        }
      }, 300);
    } else {
      setShowHcpDropdown(false);
    }
  };

  const selectHcp = (hcp) => {
    dispatch(setField({ field: 'hcpName', value: hcp.name }));
    setShowHcpDropdown(false);
  };

  // Close dropdown on outside click
  useEffect(() => {
    const handler = (e) => {
      if (hcpWrapperRef.current && !hcpWrapperRef.current.contains(e.target)) {
        setShowHcpDropdown(false);
      }
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  // Form submit (manual save)
  const handleSubmit = useCallback(async (e) => {
    e.preventDefault();
    dispatch(setSaving(true));
    dispatch(setSaveError(null));

    try {
      const payload = {
        hcp_name: form.hcpName,
        interaction_type: form.interactionType,
        date: form.date,
        time: form.time,
        attendees: form.attendees,
        topics_discussed: form.topicsDiscussed,
        materials_shared: form.materialsShared,
        samples_distributed: form.samplesDistributed,
        sentiment: form.sentiment,
        outcomes: form.outcomes,
        follow_up_actions: form.followUpActions,
        follow_up_suggestions: form.followUpSuggestions,
      };

      let res;
      if (form.interactionId) {
        res = await interactionAPI.update(form.interactionId, payload);
      } else {
        res = await interactionAPI.create(payload);
        dispatch(setInteractionId(res.data.id));
      }

      dispatch(setSavedSuccessfully(true));
      setTimeout(() => dispatch(setSavedSuccessfully(false)), 4000);
    } catch (err) {
      dispatch(setSaveError(err?.response?.data?.detail || 'Failed to save interaction.'));
    } finally {
      dispatch(setSaving(false));
    }
  }, [form, dispatch]);

  return (
    <form className="card" onSubmit={handleSubmit} id="log-interaction-form">
      <div className="card-header">Interaction Details</div>
      <div className="card-body">

        {/* Success Banner */}
        {form.savedSuccessfully && (
          <div className="success-banner" id="save-success-banner">
            ✅ Interaction {form.interactionId ? 'updated' : 'saved'} successfully! (ID: {form.interactionId})
          </div>
        )}

        {/* Row 1: HCP Name + Interaction Type */}
        <div className="form-row">
          <div className="form-group">
            <label className="form-label" htmlFor="hcp-name-input">HCP Name</label>
            <div className="hcp-input-wrapper" ref={hcpWrapperRef}>
              <input
                id="hcp-name-input"
                type="text"
                className={`form-input ${isAiFilled('hcpName') ? 'ai-filled' : ''}`}
                placeholder="Search or select HCP..."
                value={form.hcpName}
                onChange={(e) => handleHcpChange(e.target.value)}
                autoComplete="off"
              />
              {showHcpDropdown && (
                <div className="hcp-dropdown" id="hcp-dropdown">
                  {hcpSuggestions.map((h) => (
                    <div
                      key={h.id}
                      className="hcp-dropdown-item"
                      onMouseDown={() => selectHcp(h)}
                    >
                      <div className="hcp-name">{h.name}</div>
                      <div className="hcp-meta">{h.specialty} · {h.hospital}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="interaction-type-select">Interaction Type</label>
            <select
              id="interaction-type-select"
              className={`form-select ${isAiFilled('interactionType') ? 'ai-filled' : ''}`}
              value={form.interactionType}
              onChange={(e) => dispatch(setField({ field: 'interactionType', value: e.target.value }))}
            >
              {INTERACTION_TYPES.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Row 2: Date + Time */}
        <div className="form-row">
          <div className="form-group">
            <label className="form-label" htmlFor="interaction-date">Date</label>
            <input
              id="interaction-date"
              type="date"
              className={`form-input ${isAiFilled('date') ? 'ai-filled' : ''}`}
              value={form.date}
              onChange={(e) => dispatch(setField({ field: 'date', value: e.target.value }))}
            />
          </div>
          <div className="form-group">
            <label className="form-label" htmlFor="interaction-time">Time</label>
            <input
              id="interaction-time"
              type="time"
              className={`form-input ${isAiFilled('time') ? 'ai-filled' : ''}`}
              value={form.time}
              onChange={(e) => dispatch(setField({ field: 'time', value: e.target.value }))}
            />
          </div>
        </div>

        {/* Attendees */}
        <div className="form-group">
          <label className="form-label" htmlFor="attendees-input">Attendees</label>
          <input
            id="attendees-input"
            type="text"
            className={`form-input ${isAiFilled('attendees') ? 'ai-filled' : ''}`}
            placeholder="Enter names or search..."
            value={form.attendees}
            onChange={(e) => dispatch(setField({ field: 'attendees', value: e.target.value }))}
          />
        </div>

        {/* Topics Discussed */}
        <div className="form-group">
          <label className="form-label" htmlFor="topics-discussed">Topics Discussed</label>
          <textarea
            id="topics-discussed"
            className={`form-textarea ${isAiFilled('topicsDiscussed') ? 'ai-filled' : ''}`}
            placeholder="Enter key discussion points..."
            value={form.topicsDiscussed}
            onChange={(e) => dispatch(setField({ field: 'topicsDiscussed', value: e.target.value }))}
            rows={3}
          />
          <button
            type="button"
            className="voice-note-btn"
            id="voice-note-btn"
            title="Summarize from voice note (requires consent)"
          >
            <span className="btn-icon">✨</span>
            Summarize from Voice Note (Requires Consent)
          </button>
        </div>

        {/* Materials & Samples */}
        <MaterialsSection />

        {/* Sentiment */}
        <SentimentSelector />

        {/* Outcomes */}
        <div className="form-group">
          <label className="form-label" htmlFor="outcomes-textarea">Outcomes</label>
          <textarea
            id="outcomes-textarea"
            className={`form-textarea ${isAiFilled('outcomes') ? 'ai-filled' : ''}`}
            placeholder="Key outcomes or agreements..."
            value={form.outcomes}
            onChange={(e) => dispatch(setField({ field: 'outcomes', value: e.target.value }))}
            rows={2}
          />
        </div>

        {/* Follow-up Actions */}
        <div className="form-group">
          <label className="form-label" htmlFor="followup-actions">Follow-up Actions</label>
          <textarea
            id="followup-actions"
            className={`form-textarea ${isAiFilled('followUpActions') ? 'ai-filled' : ''}`}
            placeholder="Enter next steps or tasks..."
            value={form.followUpActions}
            onChange={(e) => dispatch(setField({ field: 'followUpActions', value: e.target.value }))}
            rows={2}
          />
          <FollowUpSuggestions />
        </div>

        {/* Error */}
        {form.saveError && (
          <div style={{ color: '#DC2626', fontSize: '0.8rem', marginBottom: 10 }}>
            ⚠️ {form.saveError}
          </div>
        )}

        {/* Actions */}
        <div className="form-actions">
          <button
            type="button"
            className="btn-secondary"
            id="reset-form-btn"
            onClick={() => dispatch(resetForm())}
          >
            Reset
          </button>
          <button
            type="submit"
            className="btn-primary"
            id="save-interaction-btn"
            disabled={form.isSaving}
          >
            {form.isSaving ? (
              <><span className="spinner" /> Saving...</>
            ) : (
              <>{form.interactionId ? '💾 Update Interaction' : '💾 Save Interaction'}</>
            )}
          </button>
        </div>
      </div>
    </form>
  );
}
