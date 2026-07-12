import { useSelector, useDispatch } from 'react-redux';
import { setField } from '../store/interactionSlice';

export default function FollowUpSuggestions() {
  const dispatch = useDispatch();
  const suggestions = useSelector((s) => s.interaction.followUpSuggestions);
  const currentFollowUp = useSelector((s) => s.interaction.followUpActions);

  if (!suggestions || suggestions.length === 0) return null;

  const handleClick = (suggestion) => {
    const updated = currentFollowUp
      ? `${currentFollowUp}\n• ${suggestion}`
      : `• ${suggestion}`;
    dispatch(setField({ field: 'followUpActions', value: updated }));
  };

  return (
    <div className="followup-suggestions">
      <div className="followup-suggestions-title">✨ AI Suggested Follow-ups:</div>
      {suggestions.map((s, i) => (
        <div
          key={i}
          className="followup-suggestion-item"
          onClick={() => handleClick(s)}
          title="Click to add to Follow-up Actions"
          id={`followup-suggestion-${i}`}
        >
          <span className="followup-bullet">•</span>
          {s}
        </div>
      ))}
    </div>
  );
}
