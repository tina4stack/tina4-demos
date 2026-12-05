# Contributing

Thanks for helping with the Tina4 demos. The full contributor policy lives at
https://tina4.com/general/contributing.html - this is the short version.

- **Fork and open a pull request** against `main`. A pull request merges only when the
  required checks are green.
- **One demo, four frameworks.** A demo lives under `python/`, `php/`, `ruby/` and `nodejs/`
  with the same folder name, the same routes and the same behaviour. If a framework cannot
  offer a demo, say so in the Gaps list in [README.md](README.md); the CI checks that list.
- **Every demo has a checks file.** `checks/<demo>.json` lists the requests the demo must
  answer, and the CI runs it against all four frameworks. Change the checks with the demo.
- **Demo rules.** No route takes requests without a token unless the demo cannot work
  without it, and then it answers only while `TINA4_DEBUG=true` and its README says so. The
  Auth demo signs with its own public demo key, never `TINA4_SECRET`.
- **Sign off every commit** with `git commit -s`, and agree to the
  [Contributor Licence Agreement](https://tina4.com/general/contributor-licence-agreement.html)
  on your first pull request.
- **Security issues stay private.** Don't open an issue or pull request about a
  security problem - follow [SECURITY.md](SECURITY.md).
