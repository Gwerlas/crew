Crew
====

[![pipeline status](https://gitlab.com/yoanncolin/ansible/roles/crew/badges/main/pipeline.svg)](https://gitlab.com/yoanncolin/ansible/roles/crew/-/commits/main)

Set up the workers of [crew][], the skills that run a team of coding-agent
workers on a GitLab backlog, on the host they run on.

GitLab project: [yoanncolin/ansible/roles/crew][project]

What each release changed: [CHANGELOG.md][changelog]

What it does
------------

The role does what crew's [setting-up guide][setting-up] does by hand, steps 1
to 6 and 8, at the crew release `crew_version` names:

1. the workers' user, its group shared with you and the manager, its lingering
   user manager, and your home closed to it (mode `0750`, its group not one the
   workers are in). The role adds the workers' user to `crew_groups` and never
   takes a group away, so a group dropped from `crew_groups` stays until removed
   by hand;
2. the runners your configuration needs: those your `profiles`, optional, name,
   and those of the models of crew's seed at `crew_version` whose provider an
   account's `providers` lists, the only models the pick takes. Accounts that
   list `anthropic` give Claude Code, and accounts that list `ollama` or
   `kilo-gateway` give the Kilo CLI. Claude Code is installed for the workers,
   with their token, when one of those runs on `claude-code`; the Kilo CLI,
   configured on a local Ollama, when one runs on `kilo`. When a profile names a
   model of Kilo's own gateway (`kilo/kilo-auto/free`), the role lets Kilo reach
   the gateway too. It does so without a login, where the gateway answers only
   its free models (Kilo CLI 7.8.40), as long as the workers' Kilo is never
   logged in (`kilo auth login`). The upstream hosts of those models may log
   what a run sends them and train on it, as the gateway's
   [catalogue](https://api.kilo.ai/api/gateway/models) says: keep such a profile
   to public projects;
3. the workers' GitLab tokens and git credential stores;
4. the shared directories, and the run files directory;
5. the crew release, checked out root-owned, and the installed copy: both
   skills, crew's package in `src/` and its agents in `agents/`, each from the
   releases that hold it (for `agents/`, from crew 0.31.0 on, though crew's
   guide copies it only in its releases after 0.35.0), the two skills under
   `skills/` from crew 0.55.0 on and directly under `crew_root` before it (the
   role removes the former directories from 0.55.0 on), the installed copy's
   version file, your team's configuration, the brief fragments that its `roles`
   and its `profiles` name (`roles.developer.brief`) and helpers from
   `crew_config_dir`, the GitLab scopes the workers hold a token for, and, from
   crew 0.29.0 on, the clone of the engineering handbook, which crew's `sources`
   command makes under `clones/` in `crew_root`;
6. the sudo rule that lets the manager, and no one else, run the launcher as the
   workers;
7. step 7, the skills in your own session, is yours: the guide says how;
8. the daily renewal of the GitLab tokens, a timer of the workers' user
   manager, which also runs five minutes after boot.

The tokens you give are the first install's only. The renewal rotates each one
before it expires, in the workers' home, and the role never writes a token
over one the workers already hold: putting the first one back would hand them
a revoked token.

Run it again after every change to your `.crew` directory, and to upgrade crew:
the skills, `src/` and `agents/` it installs are exactly what the release holds,
and the helpers what `crew_config_dir` holds, so a helper you removed is taken
away from the workers. Upgrade your session's plugin to the same release: the
launcher refuses a new run when the two differ. Run it again after a merge to
the handbook too: the workers read the clone, which moves only when the role
runs.

The `helpers` key of your configuration takes three forms:

- a directory name, beside `config.json`: the role copies it, and refuses a name
  that holds a slash or starts with a dot. A file the source's owner can execute
  is installed with mode 0755, any other with 0644, owned by root. A link is
  installed as its target is, and a link that points nowhere stops the run;
- an object naming a git repository at a `ref`: crew's `sources` command
  clones it. The object's keys are crew's, not the role's;
- a list of directory names and objects.

The last two need crew 0.29.0 or later: with an older `crew_version`, the role
refuses them before any change.

A branch a repository follows reaches the workers at the next run of the role,
not before.

From crew 0.55.0 on, the installed copy mirrors the release, as crew's own
checkout does: the skills go under `crew_root/skills/`, root runs
`crew_root/src/crew/crew sources`, and the launcher is
`crew_root/skills/crew-member/run`. The role refuses a `crew.launcher` that
names another path, so a team moves it when it moves to that release: change it
in your configuration before you run the role. The links in your repository's
`.claude/skills` move with it, and the role does not make them. crew's
[upgrading guide][upgrading] says which to change.

The role refuses a configuration holding a key the release no longer reads,
before it changes anything: from crew 0.29.0, `handbook_checkout`, and
`snapshot_max_age_minutes` and `probe_model` in an account. Remove them, as
crew's [upgrading guide][upgrading] says, then run the role again.

From crew 0.29.0 on, `crew.handbook` names the engineering handbook the workers
read, and crew requires it: the role refuses a configuration without it, or with
an empty or a non-string value, before it changes anything.

Requirements
------------

- systemd, for the workers' user manager, and `loginctl`;
- `git`, `curl` (Claude Code's installer), `sudo`, and `setfacl` (the `acl`
  package on Debian) with a file system that supports ACLs where
  `crew_shared_dir` lives;
- gitlab.com: crew's launcher works with no other GitLab yet;
- npm on the workers' `PATH`, when the Kilo CLI is installed (step 2);
- become: every task runs as root.

The play runs as you, the owner, with become on the role: `crew_owner` is read
from the facts, and a play run as root would make root the owner, which the role
refuses. The one who launches the workers is `crew_manager`, `crew_owner` by
default; set it to let a manager of its own launch, the owner keeping the home
sharing and the Claude token. The manager must already be a user of the host:
the role makes none and leaves its home alone. A former manager keeps its place
in `crew_group`; take it out by hand.

Supported platforms: Debian 12 and 13, and Gentoo.

Dependencies
------------

The collections in [requirements.yml](requirements.yml):
[ansible.posix][] for the shared directories' default ACL, and
[community.general][] 4.3 or later for the sudo rule.

```sh
ansible-galaxy collection install ansible.posix 'community.general:>=4.3.0'
```

Variables
---------

The defaults, with what each one is for, are in [defaults/main/](defaults/main/),
one file for the workers' setup and one for each of Claude Code and Kilo, and
`ansible-doc -t role` shows them from
[meta/argument_specs.yml](meta/argument_specs.yml). The ones you set:

| Variable             | What it holds                                                                                 |
| -------------------- | --------------------------------------------------------------------------------------------- |
| `crew_config_dir`    | Your team's `.crew` directory on the controller. Required.                                    |
| `crew_gitlab_tokens` | The workers' GitLab tokens, by group or project path. Required, vault them.                   |
| `crew_claude_token`  | The token from `claude setup-token`. Required when Claude Code is installed, vault it.        |
| `crew_version`       | The crew release to install, the one your session's plugin is at.                             |

`crew_shared_dir`, `crew_runs_dir` and `crew_root` must match `crew.shared`,
`crew.runs` and the directory of `crew.launcher` in your configuration: the
role refuses a launcher it does not install.

### Versions of Claude Code and Kilo

`crew_claude_version` and `crew_kilo_version` are `latest` by default. The
role installs Claude Code when it is missing, then leaves it to update itself;
Kilo, installed in the workers' home, cannot update itself, so the role
installs its latest release on every run. Set a version to hold the workers
there: the role installs it whenever another is in place, and turns the tool's
own update off, for the workers alone (Claude Code's through the environment
of their user manager, Kilo's in their `kilo.json`).

Example playbook
----------------

```yaml
- name: Workers of the team
  hosts: workstation
  roles:
    - role: gwerlas.crew
      become: true
      vars:
        crew_config_dir: "{{ playbook_dir }}/.crew"
        crew_version: X.Y.Z  # the release your session's plugin is at
        crew_claude_token: "{{ vault_crew_claude_token }}"
        crew_gitlab_tokens:
          example-group: "{{ vault_crew_gitlab_token }}"
```

Licence
-------

[BSD 3-Clause](LICENSE).

[crew]: https://gitlab.com/yoanncolin/agents/crew
[project]: https://gitlab.com/yoanncolin/ansible/roles/crew
[setting-up]: https://gitlab.com/yoanncolin/agents/crew/-/blob/main/docs/setting-up.md
[upgrading]: https://gitlab.com/yoanncolin/agents/crew/-/blob/main/docs/upgrading.md
[ansible.posix]: https://galaxy.ansible.com/ui/repo/published/ansible/posix/
[community.general]: https://galaxy.ansible.com/ui/repo/published/community/general/
[changelog]: https://gitlab.com/yoanncolin/ansible/roles/crew/-/blob/main/CHANGELOG.md
