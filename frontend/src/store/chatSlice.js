import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  messages: [
    {
      id: 'welcome',
      role: 'assistant',
      text: 'Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure") or ask for help.',
      timestamp: new Date().toISOString(),
    },
  ],
  isLoading: false,
  error: null,
  inputText: '',
};

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    setInputText: (state, action) => {
      state.inputText = action.payload;
    },
    addUserMessage: (state, action) => {
      state.messages.push({
        id: `user-${Date.now()}`,
        role: 'user',
        text: action.payload,
        timestamp: new Date().toISOString(),
      });
      state.inputText = '';
    },
    addAssistantMessage: (state, action) => {
      state.messages.push({
        id: `ai-${Date.now()}`,
        role: 'assistant',
        text: action.payload,
        timestamp: new Date().toISOString(),
      });
    },
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },
    setError: (state, action) => {
      state.error = action.payload;
    },
    clearMessages: (state) => {
      state.messages = initialState.messages;
    },
  },
});

export const {
  setInputText,
  addUserMessage,
  addAssistantMessage,
  setLoading,
  setError,
  clearMessages,
} = chatSlice.actions;

export default chatSlice.reducer;
