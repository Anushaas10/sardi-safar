# Interview Prep: Sardi Safar

Questions a judge or an Amazon interviewer might ask, with short model answers.
Practise saying these out loud without notes.

## AWS basics

**Q: Which AWS region does the project use, and why?**
A: ap-south-1 (Mumbai). It is the closest region to north Indian users, so it is fastest, and it has all the services we need. Resources live in one region; the console must be set to Mumbai to see them.

**Q: How does your laptop authenticate to AWS?**
A: With `aws login`, which signs in through the browser and gives the CLI temporary credentials that expire within hours. No long-lived access keys exist, so nothing can leak from the repo.

**Q: How do you avoid a surprise AWS bill?**
A: An AWS Budgets alert at $5/month emails me at 80% of actual spend and when the forecast passes $5. It does not stop spending, so I also tear down the stack with `sam delete` when I am done.

## Git and project hygiene

**Q: How do you make sure no secrets end up on GitHub?**
A: Credentials never go in code or config files. `.gitignore` blocks `.env`, `*.pem`, `*.key` and build folders, and I review `git status` before each commit.

**Q: Why is the virtual environment not in the repo?**
A: It is big and laptop-specific. The repo keeps `requirements.txt` (the recipe), and anyone can rebuild the environment from it.
