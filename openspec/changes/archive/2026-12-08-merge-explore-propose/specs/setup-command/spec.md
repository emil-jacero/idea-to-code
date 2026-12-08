## MODIFIED Requirements

### Requirement: A setup command sets up a repo
The plugin SHALL ship the command `/idea-to-code:setup`. In a repo that is not set up, it SHALL run each step of the setup that an agent can run: the OpenSpec folder with its generated skills, the OpenSpec config, the build line of the repo guide, the repo guide that the harness loads, and the name of the plugin in the settings of a harness that has such a file. It SHALL then ask the choices of the project and write `i2c.yaml` and the `## Text rules` section of the repo guide.

#### Scenario: A fresh repo
- **WHEN** the owner runs `/idea-to-code:setup` in a git repo that holds no `openspec/` folder, and answers its questions
- **THEN** the check script passes on the `i2c.yaml` of the repo
- **AND** `/idea-to-code:idea` starts a run in that repo
