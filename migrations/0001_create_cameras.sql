CREATE TABLE IF NOT EXISTS cameras (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL CHECK(length(name) BETWEEN 1 AND 120),
  protocol TEXT NOT NULL DEFAULT 'rtsp' CHECK(protocol = 'rtsp'),
  stream_ciphertext TEXT NOT NULL,
  created_at TEXT NOT NULL
);
