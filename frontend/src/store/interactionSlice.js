import { createSlice } from '@reduxjs/toolkit';

const today = new Date().toISOString().split('T')[0];
const now = new Date().toTimeString().slice(0, 5);

const initialState = {
  hcpName: '',
  interactionType: 'Meeting',
  date: today,
  time: now,
  attendees: '',
  topicsDiscussed: '',
  materialsShared: [],
  samplesDistributed: [],
  sentiment: 'Neutral',
  outcomes: '',
  followUpActions: '',
  followUpSuggestions: [],
  interactionId: null,
  isSaving: false,
  saveError: null,
  savedSuccessfully: false,
  // Track which fields were just AI-filled (for animation)
  aiFilledFields: [],
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    setField: (state, action) => {
      const { field, value } = action.payload;
      state[field] = value;
    },
    populateFromAI: (state, action) => {
      const data = action.payload;
      const filled = [];

      if (data.hcp_name) { state.hcpName = data.hcp_name; filled.push('hcpName'); }
      if (data.interaction_type) { state.interactionType = data.interaction_type; filled.push('interactionType'); }
      if (data.date) { state.date = data.date; filled.push('date'); }
      if (data.time) { state.time = data.time; filled.push('time'); }
      if (data.attendees) { state.attendees = data.attendees; filled.push('attendees'); }
      if (data.topics_discussed) { state.topicsDiscussed = data.topics_discussed; filled.push('topicsDiscussed'); }
      if (data.materials_shared?.length) { state.materialsShared = data.materials_shared; filled.push('materialsShared'); }
      if (data.samples_distributed?.length) { state.samplesDistributed = data.samples_distributed; filled.push('samplesDistributed'); }
      if (data.sentiment) { state.sentiment = data.sentiment; filled.push('sentiment'); }
      if (data.outcomes) { state.outcomes = data.outcomes; filled.push('outcomes'); }
      if (data.follow_up_actions) { state.followUpActions = data.follow_up_actions; filled.push('followUpActions'); }

      state.aiFilledFields = filled;
    },
    setFollowUpSuggestions: (state, action) => {
      state.followUpSuggestions = action.payload;
    },
    setInteractionId: (state, action) => {
      state.interactionId = action.payload;
    },
    clearAiFilledFields: (state) => {
      state.aiFilledFields = [];
    },
    setSaving: (state, action) => {
      state.isSaving = action.payload;
    },
    setSaveError: (state, action) => {
      state.saveError = action.payload;
    },
    setSavedSuccessfully: (state, action) => {
      state.savedSuccessfully = action.payload;
    },
    resetForm: () => initialState,
  },
});

export const {
  setField,
  populateFromAI,
  setFollowUpSuggestions,
  setInteractionId,
  clearAiFilledFields,
  setSaving,
  setSaveError,
  setSavedSuccessfully,
  resetForm,
} = interactionSlice.actions;

export default interactionSlice.reducer;
