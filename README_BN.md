# ICECYBER LAB Android APK

এটি Kivy-ভিত্তিক একটি basic Android HTTP security-header ও cookie auditor।

## Android ফোন দিয়ে APK বানানোর নিয়ম

1. ফোনের browser থেকে GitHub-এ sign in করো।
2. `icecyber-lab` নামে একটি নতুন repository তৈরি করো।
3. এই ZIP extract করে সব ফাইল repository-তে upload করো। `.github/workflows/build-apk.yml`-এর folder structure ঠিক রাখতে হবে।
4. Repository-এর **Actions** tab খোলো।
5. **Build ICECYBER LAB APK** workflow নির্বাচন করো।
6. **Run workflow** চাপো।
7. Build সফল হলে workflow run-এর নিচে **Artifacts** থেকে `ICECYBER-LAB-APK` ZIP ডাউনলোড করো।
8. ZIP extract করে APK install করো। Android চাইলে browser/file manager-এর জন্য install permission দাও।

## গুরুত্বপূর্ণ

- এই environment-এ APK compile করা হয়নি। GitHub Actions-এ build শেষ হলে APK artifact তৈরি হবে।
- Android-এ `localhost` মানে ফোনটি নিজে। তাই target web server ফোনেই চালাতে হবে।
- অ্যাপটি শুধু `localhost`, `127.0.0.1` এবং `::1` target গ্রহণ করে; বাইরের host ও বাইরের redirect block করে।
- এটি basic configuration auditor; পূর্ণ vulnerability scanner নয়।
- এটি Wi-Fi password cracking, account access, exploit execution বা DDoS করে না।
