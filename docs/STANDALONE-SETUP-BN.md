# joBEE Standalone Backup — Setup (একবারই করতে হবে)

এই version-টা GitHub Actions-এ চলে: প্রতি রবিবার সকাল ৯:৩২ (ঢাকা) নিজে নিজে
official Teletalk portal গুলো check করে নতুন IT সরকারি পদ পেলে mail পাঠায়।
কারো computer চালু থাকা লাগে না।

## ১. Gmail app password বানাও (sender account-এ)

1. Sender Gmail account-এ (যেখান থেকে mail যাবে) login করো।
2. Google Account → Security → **2-Step Verification** চালু করো (না থাকলে)।
3. Security → **App passwords** → নাম দাও `joBEE` → Create।
4. ১৬ অক্ষরের password-টা copy করো। **কারো সাথে share করো না, chat-এও পাঠিও না।**

## ২. GitHub repo-তে ৩টা secret বসাও

Repo → **Settings → Secrets and variables → Actions → New repository secret**

| Secret name | Value |
|---|---|
| `JOBEE_SMTP_USER` | sender Gmail address |
| `JOBEE_SMTP_PASS` | উপরের ১৬ অক্ষরের app password |
| `JOBEE_RECIPIENTS` | যাদের mail যাবে, comma দিয়ে আলাদা করে |

## ৩. Test করো

Repo → **Actions → joBEE weekly → Run workflow**।
সবুজ tick মানে চলেছে। নতুন পদ থাকলে mail যাবে, না থাকলে mail যাবে না
(শুধু log-এ "nothing new" লেখা থাকবে)।

## সীমাবদ্ধতা (সৎ কথা)

- এটি backup version: curated Teletalk portal list check করে, AI দিয়ে
  circular পড়ে যাচাই করে না। Mail-এর snippet দেখে নিজে official
  circular পড়ে যোগ্যতা/জেলা/শেষ তারিখ যাচাই করতে হবে।
- GitHub ৬০ দিন repo-তে কোনো activity না থাকলে scheduled workflow
  pause করে দিতে পারে; তখন Actions tab থেকে এক click-এ আবার চালু করা যায়।
- নতুন organisation Teletalk-এ এলে `src/standalone.py`-এর `PORTALS`
  list-এ তার portal নাম যোগ করতে হবে।
