import { useSelector, useDispatch } from 'react-redux';
import { setField } from '../store/interactionSlice';

const SENTIMENTS = [
  { value: 'Positive', emoji: '😊', colorClass: 'selected-positive' },
  { value: 'Neutral', emoji: '😐', colorClass: 'selected-neutral' },
  { value: 'Negative', emoji: '😞', colorClass: 'selected-negative' },
];

export default function SentimentSelector() {
  const dispatch = useDispatch();
  const sentiment = useSelector((s) => s.interaction.sentiment);
  const aiFilledFields = useSelector((s) => s.interaction.aiFilledFields);
  const isAiFilled = aiFilledFields.includes('sentiment');

  return (
    <div className={`sentiment-section ${isAiFilled ? 'ai-filled' : ''}`}>
      <div className="sentiment-label-title">Observed/Inferred HCP Sentiment</div>
      <div className="sentiment-options">
        {SENTIMENTS.map(({ value, emoji, colorClass }) => {
          const selected = sentiment === value;
          return (
            <label
              key={value}
              className="sentiment-option"
              id={`sentiment-option-${value.toLowerCase()}`}
            >
              <input
                type="radio"
                name="sentiment"
                value={value}
                checked={selected}
                onChange={() => dispatch(setField({ field: 'sentiment', value }))}
              />
              <div className={`sentiment-radio ${selected ? colorClass : ''}`} />
              <span className="sentiment-emoji">{emoji}</span>
              <span className="sentiment-text">{value}</span>
            </label>
          );
        })}
      </div>
    </div>
  );
}
