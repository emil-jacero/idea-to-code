# Observed schema (field names only, this machine, Plannotator 0.29.29)

Line: v (int, 1), seq (int), at (ISO string), kind, id, record (record.id == id).
Kinds on disk here: message, question, annotation, card, steps, thread_pull, project.

message.record (agent): id, project_id, thread_id, reply_to, author{kind,host,session,name}, subject, subject_question, body, created_at, resolved_at, idempotency_key, thread_name, wakes; later: attachments, inline_images, guide, ack, agent_checked_seq/at.
message.record (person) fields seen: ack_of, agent_checked_at, agent_checked_seq, attachments, author, board_request, body, created_at, deliver_now_at, deliver_now_by, delivery, id, idempotency_key, launch, named_by, own_words, person_seen_seq, project_id, read_by_agent, removed, reply_to, resolved_at, review_comments_of, review_verdict, sent_from, started_by_person, subject, subject_question, taken_back_at, thread_id, thread_name, to, took_over, wait_started_at.
message.record.ack fields seen: at, label, made_read, not_sent, note_id, read_seq, seen_at, settled_at, settled_seq (reaction when not a plain thumbs up).

question.record: id (<msg>/<key>), project_id, message_id, key, position, kind, prompt, parsed{context,choices,aliases,recommendation,suggested_text,line,stakes,why}, stopped, holds_up, asked_by_agent_id, answer, revision, sent_revision, picked_by, picked_at, sent_reply_id.

annotation.record: id, project_id, thread_id, message_id, attachment_id, path, version, [message{at} | guide{title,file,side,line_start,line_end,scope} | live{site_id,url,page_url}], annotation{...}, created_at, updated_at, removed_at, sent_reply_id.
annotation.record.annotation keys seen: id, type, text, author, blockId, startOffset, endOffset, originalText, createdA(t), startMeta, endMeta, scope, selectedText, filePath, lineStart, lineEnd, side, isQuickLabel.
Counts here: 26 lines, 13 ids; 14 message comments, 8 guide comments, 4 with neither (attachment).

Counts: messages 3114 lines / 1284 ids; questions 3897 lines / 780 ids. seq.json {"seq": N}; inbox.json keys: v, pid, port, url, version, token, serverSession, startedAt, follows, home, tailscale (token must not be copied).

SSE (GET /api/inbox/events?once=1&cursor=N): `hello` {serverSession, cursor}; `record` {seq, kind, id, ...}: message -> first(bool), message{subject...}; question -> thread_id, question{wire}; annotation -> annotation (whole record); steps/thread_pull/swarm -> thread_id only.
