# gwerlas\.crew Release Notes

**Topics**

- <a href="#v0-10-0">v0\.10\.0</a>
    - <a href="#release-summary">Release Summary</a>
    - <a href="#bugfixes">Bugfixes</a>
- <a href="#v0-9-0">v0\.9\.0</a>
    - <a href="#release-summary-1">Release Summary</a>
    - <a href="#minor-changes">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide">Breaking Changes / Porting Guide</a>
    - <a href="#bugfixes-1">Bugfixes</a>
- <a href="#v0-8-1">v0\.8\.1</a>
    - <a href="#release-summary-2">Release Summary</a>
    - <a href="#bugfixes-2">Bugfixes</a>
- <a href="#v0-8-0">v0\.8\.0</a>
    - <a href="#release-summary-3">Release Summary</a>
    - <a href="#minor-changes-1">Minor Changes</a>
    - <a href="#bugfixes-3">Bugfixes</a>
- <a href="#v0-7-0">v0\.7\.0</a>
    - <a href="#release-summary-4">Release Summary</a>
    - <a href="#minor-changes-2">Minor Changes</a>
- <a href="#v0-6-0">v0\.6\.0</a>
    - <a href="#release-summary-5">Release Summary</a>
    - <a href="#minor-changes-3">Minor Changes</a>
- <a href="#v0-5-0">v0\.5\.0</a>
    - <a href="#release-summary-6">Release Summary</a>
    - <a href="#minor-changes-4">Minor Changes</a>
- <a href="#v0-4-0">v0\.4\.0</a>
    - <a href="#release-summary-7">Release Summary</a>
    - <a href="#minor-changes-5">Minor Changes</a>
- <a href="#v0-3-0">v0\.3\.0</a>
    - <a href="#release-summary-8">Release Summary</a>
    - <a href="#minor-changes-6">Minor Changes</a>
- <a href="#v0-2-0">v0\.2\.0</a>
    - <a href="#release-summary-9">Release Summary</a>
    - <a href="#minor-changes-7">Minor Changes</a>
- <a href="#v0-1-0">v0\.1\.0</a>
    - <a href="#release-summary-10">Release Summary</a>
    - <a href="#minor-changes-8">Minor Changes</a>

<a id="v0-10-0"></a>
## v0\.10\.0

<a id="release-summary"></a>
### Release Summary

A team whose accounts list <code>kilo\-gateway</code> gets Kilo\'s gateway open\: a worker\'s run may then use one of its models\, whose hosts may log what they are sent and train on it\. The README says what logging the workers\' Kilo in changes\.

<a id="bugfixes"></a>
### Bugfixes

* Kilo configuration \- open Kilo\'s gateway when an account lists <code>kilo\-gateway</code>\, not only when a profile names one of its models\. Before\, Kilo was not allowed the provider of a gateway model the pick could take\. A team that already lists <code>kilo\-gateway</code> gets the gateway open with no edit on its side\: its upstream hosts may log what a run sends them and train on it\, as the README says \([\#21](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/21)\)\.
* README \- say that you may log the workers\' Kilo in yourself\, and that their runs then use that Kilo account and can spend its credit\; warn that some paid models of Kilo\'s gateway\, not only the free ones\, may train on what they are sent \([\#19](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/19)\)\.

<a id="v0-9-0"></a>
## v0\.9\.0

<a id="release-summary-1"></a>
### Release Summary

crew\'s bench can run as a service of the workers\' user\, started and stopped by the manager\. From crew 0\.55\.0 on\, the role installs the skills under <code>skills/</code> and the launcher moves\: see the breaking change before raising <code>crew\_version</code>\.

<a id="minor-changes"></a>
### Minor Changes

* Add <code>crew\_bench</code> and <code>crew\_bench\_dir</code>\: with <code>crew\_bench</code> true\, the role runs crew\'s bench as a user service of the workers\' user\, which the manager starts and stops with <code>bench\-ctl</code> through a sudo rule of its own\, which needs crew 0\.55\.0 or later \([\#19](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/19)\)\.

<a id="breaking-changes--porting-guide"></a>
### Breaking Changes / Porting Guide

* From crew 0\.55\.0 on\, or with a branch or a commit as <code>crew\_version</code>\, the role installs the skills under <code>crew\_root/skills/</code>\, beside <code>src/</code> and <code>agents/</code>\, and runs <code>crew\_root/src/crew/crew sources</code> as root in place of the script of <code>crew\-manager</code>\. The launcher is <code>crew\_root/skills/crew\-member/run</code>\: the role refuses a <code>crew\.launcher</code> that names another path from that release on\, and removes the <code>crew\-manager</code> and <code>crew\-member</code> directories it installed directly under <code>crew\_root</code>\. A team that links the skills in its <code>\.claude/skills</code> moves those links too\, as crew\'s upgrading guide says \([\#18](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/18)\)\.

<a id="bugfixes-1"></a>
### Bugfixes

* Add the workers\' user to <code>crew\_groups</code> with <code>append\: true</code>\, so a run no longer removes supplementary groups the user gained elsewhere\; a group dropped from <code>crew\_groups</code> now stays until removed by hand \([\#7](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/7)\)\.
* Install the workers\' Kilo CLI with <code>\-\-allow\-scripts\=\@kilocode/cli</code>\, so that npm 12 runs its postinstall script and the native binary <code>\.kilo</code> is made\, and install it again when that binary is missing\, which <code>kilo \-\-version</code> does not show \([\#19](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/19)\)\.
* Refuse a team configuration without <code>crew\.handbook</code> before anything changes\: from crew 0\.29\.0 on crew requires the key\, and checks it only when <code>manager\.py sources</code> clones the handbook\, at the last task of the run \([\#6](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/6)\)\.

<a id="v0-8-1"></a>
## v0\.8\.1

<a id="release-summary-2"></a>
### Release Summary

The role installs the brief fragments a team names under <code>roles</code>\, and the runners its accounts\' providers call for\, as crew 0\.51\.0 lets a team configure them\; a configuration with no <code>profiles</code> is accepted\.

<a id="bugfixes-2"></a>
### Bugfixes

* Install the brief fragments that <code>roles</code> names\, beside those of <code>profiles</code>\, and accept a configuration with no <code>profiles</code>\, optional since crew 0\.51\.0\. A brief named only under <code>roles</code> was never copied to <code>crew\_root</code>\.
* Install the runners of the models of crew\'s seed whose provider an account\'s <code>providers</code> lists\, beside those of <code>profiles</code>\. A team whose accounts list <code>anthropic</code> now gets Claude Code and needs <code>crew\_claude\_token</code>\, whatever its profiles\. One whose accounts list <code>ollama</code> or <code>kilo\-gateway</code> gets the Kilo CLI and needs npm on the workers\' <code>PATH</code>\.

<a id="v0-8-0"></a>
## v0\.8\.0

<a id="release-summary-3"></a>
### Release Summary

A team helper new to <code>crew\_config\_dir</code> keeps its execute bit\, so adding one no longer stops every worker launch\, and the role installs crew 0\.40\.0 by default\.

<a id="minor-changes-1"></a>
### Minor Changes

* <code>crew\_version</code> defaults to 0\.40\.0\, from 0\.36\.0\.

<a id="bugfixes-3"></a>
### Bugfixes

* A team helper new to <code>crew\_config\_dir</code> is installed with its execute bit when the source\'s owner can execute it\, instead of without\, which made crew refuse every worker launch\. A helper installed before is brought to the same mode\, and no helper is writable by group or others\. A link is installed as its target\, and a link that points nowhere now stops the run\, naming it \([\#8](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/8)\)\.

<a id="v0-7-0"></a>
## v0\.7\.0

<a id="release-summary-4"></a>
### Release Summary

Lets a manager with a Unix user of its own launch the workers \(<code>crew\_manager</code>\)\, and installs crew 0\.36\.0 by default\.

<a id="minor-changes-2"></a>
### Minor Changes

* <code>crew\_manager</code>\, <code>crew\_owner</code> by default\, names the user who launches the workers\: the sudo rule that runs the launcher as <code>crew\_user</code>\, a place in <code>crew\_group</code>\, and <code>crew\_runs\_dir</code> and what it holds\. <code>crew\_owner</code> keeps the home sharing and the Claude token\, and loses the rule when it is not the manager\. The role refuses a <code>crew\_manager</code> that is root\, <code>crew\_user</code> or no user of the host\, as it does for <code>crew\_owner</code>\. A change of <code>crew\_manager</code> hands <code>crew\_runs\_dir</code> and what it holds to the new manager\; the former one keeps its place in <code>crew\_group</code> \([\#12](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/12)\)\.

<a id="v0-6-0"></a>
## v0\.6\.0

<a id="release-summary-5"></a>
### Release Summary

Installs the agents of the crew release beside its skills\, so that a session that links the installed copy finds the reviewer agent\.

<a id="minor-changes-3"></a>
### Minor Changes

* Install the <code>agents/</code> directory of the crew release beside the skills in <code>crew\_root</code>\, root\-owned\, when the release holds it \(crew 0\.31\.0 and later\)\. The files a release no longer holds are removed\, and a release without <code>agents/</code> leaves none \([\#10](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/10)\)\.

<a id="v0-5-0"></a>
## v0\.5\.0

<a id="release-summary-6"></a>
### Release Summary

Lets the workers\' Kilo reach Kilo\'s own gateway\, for a profile that names one of its models\.

<a id="minor-changes-4"></a>
### Minor Changes

* Let the workers\' Kilo reach Kilo\'s own gateway when a profile on <code>kilo</code> names one of its models \(<code>kilo/…</code>\, such as <code>kilo/kilo\-auto/free</code>\)\, beside the local Ollama\.

<a id="v0-4-0"></a>
## v0\.4\.0

<a id="release-summary-7"></a>
### Release Summary

Installs crew 0\.32\.0 by default\, with the <code>src/</code> directory of its release beside the skills\, which crew\'s scripts import from that release on\.

<a id="minor-changes-5"></a>
### Minor Changes

* Install the <code>src/</code> directory of the crew release beside the skills in <code>crew\_root</code>\, root\-owned\, when the release holds <code>src/crew/</code>\, which its scripts import\. The role prunes from it what the release no longer holds\, and leaves no <code>src/</code> for a release without it \([\#9](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/9)\)\.

<a id="v0-3-0"></a>
## v0\.3\.0

<a id="release-summary-8"></a>
### Release Summary

Installs crew 0\.30\.0 by default\, and takes a team\'s helpers from a git repository at a ref as well as from a directory beside its configuration\.

<a id="minor-changes-6"></a>
### Minor Changes

* Accept <code>helpers</code> in the team\'s configuration as a directory name\, an object naming a git repository\, or a list of them\. The role copies each directory and leaves the repositories to <code>manager\.py sources</code>\. It refuses a repository or a list before any change when <code>crew\_version</code> is older than 0\.29\.0 \([\#4](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/4)\)\.

<a id="v0-2-0"></a>
## v0\.2\.0

<a id="release-summary-9"></a>
### Release Summary

Installs crew 0\.29\.0 by default\, and with it the clone of the engineering handbook that crew\'s workers read\.

<a id="minor-changes-7"></a>
### Minor Changes

* Install crew 0\.29\.0 by default\, and from that release on run <code>manager\.py sources</code> at the end of every run\, which clones the engineering handbook under <code>clones/</code> in <code>crew\_root</code>\; an older release installs as before\. The role refuses a configuration that still holds <code>handbook\_checkout</code>\, or <code>snapshot\_max\_age\_minutes</code> or <code>probe\_model</code> in an account\, before any change \([\#5](https\://gitlab\.com/yoanncolin/ansible/roles/crew/\-/issues/5)\)\.

<a id="v0-1-0"></a>
## v0\.1\.0

<a id="release-summary-10"></a>
### Release Summary

First release\: the role that sets up crew\'s workers\, extracted from the playbook that ran them\, at crew 0\.22\.0\.

<a id="minor-changes-8"></a>
### Minor Changes

* Set up crew\'s workers on a host\, as crew\'s setting\-up guide does by hand\, steps 1 to 6 and 8\: the workers\' user\, the runners the team\'s profiles name \(Claude Code\, the Kilo CLI\) at <code>latest</code> or a pinned version\, the GitLab tokens\, the shared directories\, the installed copy of a crew release with the team\'s configuration\, the sudo rule and the daily token renewal\.
