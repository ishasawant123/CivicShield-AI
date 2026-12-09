USE civicshield;

INSERT INTO assessment_questions (question_text, topic, weight, recommendation) VALUES
('Do you use multifactor authentication (MFA) on your important accounts, such as email and banking?', 'mfa', 3,
 'Turn on multifactor authentication for your email, banking and social media accounts. It stops most account takeovers even if your password leaks.'),
('Do you use a different password for each of your important accounts?', 'passwords', 3,
 'Use a unique password for every important account. Reusing one password means a single leak can expose all your accounts.'),
('Are your passwords long (12+ characters) and hard to guess, rather than names, birthdays or simple words?', 'passwords', 2,
 'Create longer passwords or passphrases of 12 or more characters. Avoid names, birthdays and common words.'),
('Do you check the sender and the link before clicking on links in emails, SMS or chat messages?', 'phishing', 3,
 'Before clicking, check who sent the message and where the link really goes. When in doubt, open the official website or app yourself instead.'),
('Do you refuse to share OTPs, PINs or passwords with anyone, even someone claiming to be from your bank?', 'phishing', 3,
 'Never share OTPs, PINs or passwords with anyone. Banks and genuine organisations will not ask for them by call, SMS or chat.'),
('Do you install security updates for your phone, computer and apps regularly?', 'updates', 2,
 'Turn on automatic updates. Updates fix known security holes that attackers actively use.'),
('Do you lock your phone and computer with a PIN, password or biometric?', 'devices', 2,
 'Set a screen lock on all your devices so that a lost or stolen device does not expose your data.'),
('Do you avoid doing banking or entering passwords while connected to public Wi-Fi?', 'network', 1,
 'Avoid banking or logging into important accounts on public Wi-Fi. Use your mobile data instead.'),
('Do you keep a backup of your important files and photos?', 'backup', 1,
 'Back up important files to a cloud service or an external drive so you can recover them after theft, damage or ransomware.'),
('Do you know how to report a suspected online scam or fraud (for example the national cybercrime portal or your bank)?', 'reporting', 2,
 'Learn where to report fraud. In India you can use the National Cyber Crime Reporting Portal (cybercrime.gov.in) or call 1930, and also inform your bank immediately.');