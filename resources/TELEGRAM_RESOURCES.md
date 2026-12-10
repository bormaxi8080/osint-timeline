# Telegram Tools, Articles, and Resources

Compiled from **185 timeline issues published between April 6, 2023 and October 22, 2026**, with duplicate mentions consolidated and resources grouped by task.

**Issue** refers to the timeline issue number. Links point to the resources mentioned in those issues. Descriptions reflect the timeline entries; the tools' current availability and functionality have not been verified.

## 1. Finding Channels, Groups, and Messages

| Tool | Purpose | Issue |
|---|---|---|
| [TGStat](https://tgstat.ru/en) | Directory of Telegram channels and groups. | 5 |
| [TGScan](https://github.com/tgscan-dev/tgscan) | Search for channels, groups, and chat history. | 95 |
| [Telegram Search Engine / OkSearchBot](https://t.me/OkSearchBot) | Keyword search across groups, channels, bots, and posts. | 96 |
| [GroupDa](https://groupda.com/telegram/group/find) | Search engine for Telegram groups. | 113 |
| [Telemetry](https://www.telemetryapp.io/product) | Advanced Telegram search and analytics. | 26, 154 |
| [Telegago](https://bellingcat.gitbook.io/toolkit/more/all-tools/telegago) | Google Custom Search engine for public Telegram content. | 155 |
| [Telegram Posts Search / DeadDrop](https://deaddrop.theosintconsultants.com/dashboard) | Search a database of Telegram posts and channels. | 154 |
| [Telegram Similar Channels Search](https://github.com/SocialLinks-IO/telegram-similar-channels) | Find similar channels through a CLI or Maltego integration. | 37 |
| [Telegram Snowball Sampling](https://github.com/thomasjjj/Telegram-Snowball-Sampling) | Discover related channels through forwarded messages. | 52 |
| [Social Search CSE](https://cse.google.com/cse?cx=029ffbc44aa3946cb) | Search across multiple social platforms, including Telegram. | 127 |
| [Wayback Machine Telegram Collection Search](https://web.archive.org/collection-search/telegram/) | Search archived Telegram pages, including potentially deleted content. | 84 |

## 2. Message Collection, Monitoring, Export, and Archiving

| Tool | Purpose | Issue |
|---|---|---|
| Telegram Scraper (`https://github.com/unnohwn/telegram-scraper`, unavailable) | Collect messages and media through Telethon, with continuous monitoring and export. | 84 |
| [TeleParser](https://github.com/artmih24/TeleParser) | Parse chats and channels with lemmatization; export to JSON, CSV, and MongoDB. | 71 |
| [Telegram Post Downloader / TelegramOSINTPolo](https://github.com/Ironship/TelegramOSINTPolo) | Download posts from multiple channels within a selected date range and analyze them using an LLM. | 105 |
| [TEx — Telegram Explorer](https://github.com/guibacellar/TEx) | Collect and process large volumes of Telegram group data for investigations. | 28 |
| [Streaming Overseer](https://github.com/afolivieri/streaming_overseer) | Monitor channels for keywords and forward matching messages to a separate channel. | 55 |
| [telegram_backup](https://github.com/fabianonline/telegram_backup) | Java application for backing up Telegram data. | 9 |
| [Telegram History Dump](https://github.com/tvdstaaij/telegram-history-dump) | Back up chat history using telegram-cli. | 117 |
| [Telegram Files](https://github.com/jarvis2f/telegram-files) | Self-hosted file downloader for continuous, unattended operation. | 105 |
| [V2RayCollector](https://github.com/mrvcoder/V2rayCollector) | Specialized collection of V2Ray configurations from Telegram channels. | 120 |
| V2Ray Configurations Hub (`https://github.com/eQnz/configs-collector-v2ray`, unavailable) | Collect, process, classify, and deduplicate proxy configurations from public channels. | 121 |

## 3. Investigating Accounts, Activity, and Relationships

| Tool | Purpose | Issue |
|---|---|---|
| [Telerecon](https://github.com/sockysec/Telerecon) | Comprehensive framework covering profile metadata, messages, activity, entity extraction, relationship graphs, and geographic analysis. | 115 |
| [SilverTGOSINT](https://github.com/silverxpymaster/silvertgosint) | Collect messages from selected users in groups and analyze their activity. | 108 |
| [TeleTracker](https://github.com/tsale/TeleTracker) | Python scripts for gathering channel information and sending messages. | 58 |
| [TGSpyder](https://github.com/Darksight-Analytics/tgspyder) | Telegram OSINT CLI tool by Darksight Analytics. | 141 |
| Telegram Checker (`https://github.com/unnohwn/telegram-checker`, unavailable) | Check whether an account exists for a phone number and retrieve profile photos and information as JSON. | 87 |
| [User Scanner](https://github.com/kaifcodec/user-scanner) | Check username availability across platforms, including Telegram. | 141 |
| [Telephasma](https://github.com/vxshellew/Telephasma) | Analyze gift networks, users, and relationships with channel owners through bio information. | 145 |
| [TGeocoder](https://github.com/MJCruickshank/TGeocoder) | Extract geographic references from messages and determine event coordinates. | 92 |
| [CCTV — Close-Circuit Telegram Vision](https://github.com/IvanGlinkin/CCTV) | Geographic analysis through the Telegram API, described in the issue as a tool for determining user locations. | 56 |
| [Cold Relation](https://coldrelation.com/login) | General-purpose OSINT platform with Telegram among its SOCMINT capabilities. | 139 |

## 4. Analyzing Content, Narratives, and Exported Data

| Tool | Purpose | Issue |
|---|---|---|
| [Telegram Keyword Trends](https://github.com/thomasjjj/tg-keyword-trends) | Analyze the emergence and spread of keywords, hate speech, disinformation, and narratives. | 5 |
| [TelAnalysis](https://github.com/krakodjaba/telanalysis) | Telegram analysis tool; the timeline does not describe its features in detail. | 71 |
| [Gephi](https://gephi.org/) | Graph analysis and visualization; mentioned in the context of Telegram and disinformation research. | 5 |
| [LetsData](https://letsdata.net/) | Semantic monitoring of coded language, coordination, and narrative shifts, including on Telegram. | 137 |
| [Warofwords](https://warofwords.info/) | Search video transcripts from multiple sources, including Telegram channels. | 62 |
| [Space Frontiers](https://spacefrontiers.org/) | AI-powered question answering over selected datasets, with Telegram listed among the sources. | 123 |
| [Telegram Hidden Messages Decoder](https://github.com/rawrdcore/tg-hidden-messages-decoder) | Decoder for hidden Telegram messages; the issue does not explain the mechanism. | 136 |
| [MedPack](https://github.com/vtvz/medpack) | Process medical documents from Telegram exports with OCR, metadata extraction, and structured PDF generation. | 136 |
| [Voice Note Transcription and Summarizer Bot](https://github.com/aviaryan/voice-transcribe-summarize-telegram-bot) | Transcribe and summarize voice messages using Whisper and Llama 3 through the Groq API. | 103 |

## 5. Telegram OSINT Articles, Guides, and Videos

| Resource | Topic | Issue |
|---|---|---|
| [Best Online Tools for Telegram Investigations](https://medium.com/@TheInvestigatorBlog/best-online-tools-for-telegram-investigations-9746b17c90d8) | Overview of online tools for Telegram investigations. | 11 |
| [Understanding Telegram for OSINT Research](https://www.authentic8.com/blog/telegram-osint-research) | Using Telegram in OSINT research. | 117, 134 |
| [OSINT Methodology: How to Investigate Illegal Content in Telegram Chats](https://soxoj.substack.com/p/osint-methodology-how-to-investigate) | Methodology for investigating illegal content in chats. | 68 |
| [Leveraging Telegram for OSINT Purposes](https://www.youtube.com/watch?v=e_aXQYq2l6U) | Video about using Telegram for OSINT. | 74 |
| [Python for Telegram OSINT](https://publication.osintambition.org/python-for-telegram-osint-automate-telegram-threat-intel-monitoring-bdc21195575c) | Step-by-step guide to building a Python and Telethon scraper for threat monitoring. | 79 |
| [Telegram Posts OSINT via Dorking](https://osintteam.blog/telegram-posts-osint-via-dorking-114df64f30c4) | Finding Telegram posts using search operators. | 135 |
| [Henk van Ess — Online Research Guide](https://gijn.org/resource/online-research-guide-with-henk-van-ess/) | Collection of guides that includes search techniques for TikTok and Telegram. | 135 |
| [How to Use Bellingcat’s Telegram Phone Number Checker](https://www.youtube.com/watch?v=TLJgnlilEBs) | Video tutorial on checking phone numbers. | 49 |
| [You Can’t Hide on Telegram](https://hackers-arise.com/open-source-intelligence-or-osint-you-cant-hide-on-telegram/) | Article about investigating digital traces on Telegram. | 158 |
| [12 Best Telegram Search Engines](https://techtactician.com/find-telegram-channels-best-search-engines/) | Overview of search engines for channels and groups. | 138 |

## 6. Investigation Case Studies Involving Telegram Analysis

- [The Death and Revival of Russian Occupation Telegram Channels](https://texty.org.ua/articles/109498/smert-i-vidrodzhennya-rosijskyh-okupacijnyh-telehram-kanaliv/) — investigation of a network of occupation-related Telegram channels. The issue also includes a [LinkedIn write-up](https://www.linkedin.com/pulse/death-revival-russian-occupation-telegram-channels-maxim-marshak). **Issue 5**.
- [Incitement to Kill](https://www.info-res.org/post/incitement-to-kill-tracking-hate-speech-targeting-ukrainians-during-russia-s-war-in-ukraine) — research into hate speech targeting Ukrainians, including Telegram analysis. **Issue 5**.
- [Unmasking Maskov — Bellingcat](https://www.bellingcat.com/news/2025/03/06/unmasking-maskov-how-bellingcat-found-a-man-outfitting-russian-neo-nazis/) — case study identifying a Telegram group administrator and his connection to a clothing brand. **Issue 101**.

## 7. Security, Privacy, and Vulnerability Research

| Resource | Purpose or Topic | Issue |
|---|---|---|
| [Telegram STUN Interception Tool](https://websec.nl/downloads) | Tool for studying STUN leaks; described in the timeline as a way to reveal a conversation partner’s network information. | 20 |
| [Matkap](https://github.com/0x6rss/matkap) | Research interactions with Telegram bots that may pose security risks. | 125 |
| [TeleStrike](https://github.com/er4vn/TeleStrike) | Utility for testing Telegram account security. | 147 |
| [Telegram Shows Deleted Messages](https://habr.com/ru/articles/787642/) | Article about deleted messages and their visibility. | 42 |
| [What’s Wrong with Stickers in Telegram?](https://hackernoon.com/whats-wrong-with-stickers-in-telegram-deanonymize-anonymous-channels-in-two-clicks) | Article about deanonymizing channels through stickers. | 141 |
| [Registering Without a SIM Card Using a +888 Number](https://habr.com/ru/news/703950/) | Guide to registering a Telegram account with a virtual number. | 48 |
| [Installing Telegram on Kali Linux](https://spy-soft.net/telegram-kali-linux/) | Practical installation and setup guide. | 73 |
| [How Is Telegram Connected to the FSB?](https://www.youtube.com/watch?v=s7pnANMPigg) | Video investigation into alleged connections and their implications for users. | 114 |
| [Why Doesn’t Ukraine Restrict Use of Telegram?](https://kyivindependent.com/yaroslav-azhnyuk-why-doesnt-ukraine-restrict-use-of-the-russian-telegram-app/) | Opinion article about the risks of using Telegram. | 1 |
| [Operation Zero and a Bounty for Hacking Telegram](https://theins.ru/news/279855) | News article about the vulnerability market. | 103 |
| [Blocking OSINT Project Channels](https://www.linkedin.com/posts/osintech_telegram-has-blocked-telegram-channels-of-activity-7344401462338203648-kXhr) | Post about the blocking of Russian and Ukrainian OSINT channels. | 117 |

## 8. Automation, Integrations, Clients, and Development

| Tool | Purpose | Issue |
|---|---|---|
| [Telegram MCP Server](https://github.com/chigwell/telegram-mcp) | Give MCP clients access to chats, groups, messages, media, contacts, and settings through Telethon. | 159 |
| [Telegram Automation & Safety Tool](https://github.com/r0otk3r/telegram-tool) | Username validation, group member extraction, and rate-limited message sending. | 134 |
| [TGConvertor](https://github.com/nazar220160/TGConvertor) | Convert sessions between Pyrogram, Kurigram, Telethon, and TDATA formats. | 136 |
| [TelegramReceiver](https://github.com/prilive-com/telegramreceiver) | Go library for receiving bot updates through webhooks and long polling. | 145 |
| [telegram_ex](https://github.com/lsdrfrx/telegram_ex) | Elixir library for building Telegram bots. | 161 |
| [TGT](https://github.com/FedericoBruzzone/tgt) | Terminal Telegram client written in Rust. | 80 |
| [Telepipe](https://github.com/Linuxmaster14/telepipe) | Send Telegram messages from the command line. | 120 |
| [Telegram Message Forwarder Bot](https://github.com/viperadnan-git/telegram-message-forwarder-bot) | Automatically forward new messages. | 121 |
| [TG Auto Poster](https://github.com/qwertyadrian/TG_AutoPoster) | Repost content from VK to Telegram. | 121 |
| [POST4U](https://github.com/ShadowSlayer03/Post4U-Schedule-Social-Media-Posts) | Schedule and automatically publish content, including to Telegram. | 159 |
| [ChatGPT Telegram Commentator](https://github.com/DARKM00N1337/ChatGPT_Telegram_Commentator) | Automatically write comments on a user’s behalf. | 83 |
| [Matterbridge](https://github.com/42wim/matterbridge) | Bridge Telegram with other messengers and chat platforms. | 88 |
| [mail2telegram](https://github.com/TBXark/mail2telegram) | Forward email to Telegram through Cloudflare Email Routing. | 170 |
| [Telegram Sync for Obsidian](https://github.com/soberhacker/obsidian-telegram-sync) | Transfer messages, files, images, and transcripts to Obsidian. | 140 |
| [Get SMS Online — Python Client](https://github.com/getsms-online/get.sms.online-python) | Receive SMS messages and verification codes through an API, including for Telegram. | 164 |

## 9. Group Management, Moderation, and Specialized Bots

| Tool | Purpose | Issue |
|---|---|---|
| [Telegram Join Captcha Bot](https://github.com/J-Rios/TLG_JoinCaptchaBot) | Verify new members using a CAPTCHA and remove those who fail. | 112 |
| [Samurai](https://github.com/Priler/samurai/tree/main) | Moderation with reports, logs, profanity filtering, AI anti-spam, and NSFW detection. | 150 |
| Telegram Reporter Tool (`https://github.com/Telegram-Reporter/Telegram-Reporter-Tool`, unavailable) | Automate reporting and provide additional management functions. | 132 |
| [Whisper Bot](https://github.com/salatcs/whisper-telegram) | Post messages in public groups whose contents are visible to the sender and a selected recipient. | 142 |
| [Photo Video Watermark](https://github.com/h1w/photo-video-watermark) | Add watermarks to photos and videos through a bot. | 103 |
| [Google Drive Telegram Bot](https://github.com/viperadnan-git/google-drive-telegram-bot) | Manage, clone, and upload files to Google Drive. | 57 |
| [Telegram Drive](https://github.com/caamer20/Telegram-Drive) | Desktop application that uses Telegram as file storage. | 156 |
| [TorrentHunt](https://github.com/hemantapkh/TorrentHunt) | Telegram bot for working with torrents. | 57 |

## 10. Directories, Collections, and Resource Databases

| Resource | Contents | Issue |
|---|---|---|
| [cqcore / Telegram-OSINT](https://github.com/cqcore/Telegram-OSINT) | Dedicated collection of Telegram OSINT resources. | 5 |
| [I-Intelligence — Telegram OSINT](https://www.osinthandbook.com/telegram) | Collection of Telegram tools. | 131 |
| [Awesome Telegram Resources](https://github.com/ebertti/awesome-telegram) | Collection of Telegram resources. | 140 |
| [TeleBotList](https://github.com/MoonWalker440/TeleBotList) | Collection of Telegram bot source code on GitHub. | 150 |
| GitHub Topic: telegram-channel-scraper (`https://github.com/topics/telegram-channel-scraper`, unavailable) | Directory of channel data collection projects. | 115 |
| [Country-Specific OSINT Bots](https://airtable.com/appDoj6MX1GxpMJ8e/shrGXOv6HGjLojFfE/tbleF3EFRKW4Uf3Ak) | Telegram bots for country-specific OSINT. | 26 |
| [OSINT Services and Bots](https://osintbot.gitbook.io/podborka-ssylok-dlya-probiva/boty-telegram-dlya-probiva) | Collection of OSINT services and Telegram bots. | 70 |
| [FindMini](https://www.findmini.app) | Directory and statistics for Telegram bots and TON mini apps. | 171 |
| [The OSINT Toolbox](https://the-osint-toolbox.com/) | Search across cqcore collections, including Telegram-OSINT. | 67 |
| [Data-OSINT](https://github.com/cqcore/Data-OSINT) | General collection of data acquisition sources that includes Telegram. | 22 |
| [Social Media Search Tools](https://start.me/p/RMKeQv/search-social-media) | Collection of tools and guides, including Telegram channel search. | 134 |
| [I-Intelligence — SOCMINT](https://www.osinthandbook.com/facebook) | General collection of social platform resources, including Telegram. | 131 |
| [Social Media OSINT Tools](https://www.osintguide.com/en/tools/category/social-media) | Directory of social platform tools with a Telegram category. | 174 |
| [Austria OSINT](https://osintteam.blog/osint-austria-188ac5b7ed5e) | Regional collection that includes Telegram OSINT channels. | 99 |

[Issue 180](../timelines/osintech-timeline_180_17.09.2026.md) also contains an entry titled **“Awesome Telegram. Apps, Bots, Bot Templates, Libraries”**, but provides no link. That entry alone does not identify a specific repository.

## 11. Related Tools Using Telegram for Control or Notifications

In these entries, Telegram serves as an interface or a delivery channel for results.

| Tool | Telegram Connection | Issue |
|---|---|---|
| [JAuth](https://github.com/Jipok/Jauth) | Authentication for self-hosted applications through Telegram and SSH. | 144 |
| [Bandcamp Parser](https://github.com/andrey-rodionov/bandcamp-parser) | Notifications about new music releases. | 146 |
| [Whiteintel](https://whiteintel.io/) | Monitor Telegram alongside dark web forums and stealer logs to detect compromised accounts. | 151 |
| TLDSweep (`https://github.com/DarkWebInformer/TLDSweep`, unavailable) | Domain and lookalike registration alerts through Telegram and Discord. | 156 |
| [Freqtrade](https://github.com/freqtrade/freqtrade) | Control a trading bot through Telegram. | 165 |
| [Birdy-Edwards](https://github.com/jeet-ganguly/birdy-edwards) | Deliver PDF investigation reports to Telegram. | 177 |
| [Mensarium](https://github.com/NGdust/mensarium) | Assign tasks to a self-hosted AI agent through Telegram. | 184 |
| [WhatsApp Spy](https://github.com/wellrodrig/Whatsapp-Spy) | Telegram is listed as a delivery channel for logs collected from other applications. | 87 |
