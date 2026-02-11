ALTER TABLE messages
  ADD COLUMN IF NOT EXISTS source VARCHAR(16) NOT NULL DEFAULT 'web',
  ADD COLUMN IF NOT EXISTS telegram_chat_id BIGINT,
  ADD COLUMN IF NOT EXISTS telegram_message_id BIGINT;

CREATE UNIQUE INDEX IF NOT EXISTS uq_telegram_message
  ON messages(telegram_chat_id, telegram_message_id)
  WHERE telegram_chat_id IS NOT NULL AND telegram_message_id IS NOT NULL;
