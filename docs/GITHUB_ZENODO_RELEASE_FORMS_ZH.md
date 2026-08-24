# Starboat GitHub / Release / Zenodo 发布表单

对应：project release v1.9 / manuscript v1.0

## A. GitHub 新建仓库表单

- Owner：你的 GitHub 账号
- Repository name：`starboat-mci-finite-establishment`
- Description：`Reproducible linear-kinetic and EPOCH 1D3V workflows for finite-establishment accessibility and concentration-dependent nonlinear suppression of magnetoacoustic cyclotron modes driven by D-3He fusion-born protons.`
- Visibility：`Public`
- Initialize with README：`No`
- Add .gitignore：`No`
- Add license：`No`（包内已有 LICENSE）
- Default branch：`main`

Topics：

`plasma-physics`
`nuclear-fusion`
`kinetic-theory`
`particle-in-cell`
`epoch`
`mci`
`ion-cyclotron-emission`
`energetic-particles`
`finite-time-instability`
`reproducible-research`

上传方法：解压 `Starboat_GitHub_repo_20260824_v1.9.zip`，把里面的仓库根目录内容提交到 GitHub；不要把这个 ZIP 本身作为唯一仓库文件。

## B. GitHub Release 表单

- Tag：`v1.9`
- Target：`main`
- Release title：`v1.9 — Hostile-review repaired finite-establishment MCI submission candidate`
- Pre-release：`No`
- Latest release：`Yes`

Release notes：

> This release freezes the hostile-review repaired publication layer for finite-establishment accessibility of magnetoacoustic cyclotron modes driven by D-3He fusion-born protons.
>
> The nonlinear evidence is sequentially prospective rather than a single retrospective five-point scan. H1C at n_p/n_e=1e-3 was independently frozen and satisfies the confirmatory establishment criteria. After H1C was frozen, S4/S3A at 5e-5 and 1e-5 were prospectively specified and are classified as establishment not detected. After those results were frozen, M1/M2 at 3e-4 and 1e-4 were separately preregistered as an intermediate refinement and are also classified as establishment not detected.
>
> Among sampled concentrations, 1e-3 is the lowest tested detected point and 3e-4 is the highest tested not-detected point. The sampled classification changes between them for the present homogeneous 1D3V 3-tau_p protocol. A unique or universal nonlinear critical concentration is not inferred.
>
> The release also preserves the linear resonance/harmonic and abundance-continuation results, the orbit-conditioned arbitrary-VDF sampled modal contrast, frozen EPOCH protocols and exact decks, compact energy and magnetic-spectral diagnostics, decision tables, and SHA-256 provenance.
>
> Important boundaries: the orbit-derived VDF is linear/modal only; the PIC layer retains the favourable-ring family; PIC n_p/n_e is not numerically identified with the B20 linear n_p/n_D K1 continuation; the sampled modal K1-null does not exclude nonmodal, global, externally driven or other untested mechanisms.

建议 GitHub Release assets：

1. `Starboat_NF_nonlinear_supplementary_reproducibility_20260824_v1.3.zip`
2. `Starboat_release_SHA256_20260824_v1.9.txt`

GitHub 自己会为 tag 生成 source ZIP/tar.gz，因此不必把 `Starboat_GitHub_repo_20260824_v1.9.zip` 再作为 Release asset 上传。

## C. Zenodo 上传表单

- Resource type：`Software`
- Title：`Finite-establishment MCI reproducibility workflows for D-3He fusion-born protons`
- Version：`1.9`
- Publication date：实际 GitHub Release / Zenodo Publish 日期
- Creators：`Yuzhan Zhang`
- Affiliation：`Independent Researcher`
- ORCID：`0009-0000-3121-7972`
- Language：`English`
- Access right：`Open Access / Public`
- License：`MIT`（并在 Description 中明确 third-party exclusions）
- Keywords：
  - magnetoacoustic cyclotron instability
  - ion cyclotron emission
  - fusion-born protons
  - D-3He fusion
  - energetic particles
  - EPOCH
  - particle-in-cell
  - kinetic theory
  - finite-establishment accessibility
  - reproducible research

Description：

> This record archives the reproducibility release accompanying a study of finite-establishment accessibility of magnetoacoustic cyclotron modes driven by D-3He fusion-born protons.
>
> The release combines a source-faithful classical linear-kinetic workflow, resonance and cyclotron-harmonic analysis, energetic-proton abundance continuation, orbit-conditioned sampled arbitrary-VDF modal calculations, and sequentially prospectively specified EPOCH 1D3V tests.
>
> The nonlinear evidence was accumulated in chronological frozen stages. H1C at n_p/n_e=1e-3 satisfies the independently predeclared confirmatory establishment criteria. S4/S3A at 5e-5 and 1e-5 were frozen only after H1C and are classified as establishment not detected. M1/M2 at 3e-4 and 1e-4 were frozen only after S4/S3A and are also classified as establishment not detected.
>
> Among sampled concentrations, 1e-3 is the lowest tested point classified as establishment detected and 3e-4 is the highest tested point classified as establishment not detected. The sampled classification changes between these concentrations for the present homogeneous 1D3V 3-tau_p protocol. The simulations do not establish a unique or universal nonlinear critical concentration.
>
> The archive contains frozen protocols, exact EPOCH input decks, compact species-energy and magnetic-spectral diagnostics, decision tables, analysis code, raw-SDF SHA-256 inventories, raw archive hashes, and package manifests. Orbit-conditioned arbitrary-VDF calculations form a sampled linear modal contrast only; no orbit-conditioned or open-residence PIC simulation is claimed.
>
> Project-owned code, documentation and derived data are released under the MIT License unless otherwise noted. Third-party software and data remain subject to their original licences; see LICENSE_SCOPE.md and the third-party documentation in the repository.

Related identifiers / links：

- GitHub repository URL：发布后填
- GitHub Release URL：发布后填
- Associated manuscript：投稿后可补 DOI / journal link

推荐上传/关联对象：

1. GitHub v1.9 release（通过 Zenodo-GitHub integration 自动归档，或手工上传 source archive）；
2. `Starboat_NF_nonlinear_supplementary_reproducibility_20260824_v1.3.zip`；
3. `Starboat_release_SHA256_20260824_v1.9.txt`。

不建议把内部灾难恢复用的 `Starboat_project_code_master_20260824_v1.9.zip` 作为主要公开 Zenodo 数据对象；它包含大量历史冻结资产，适合内部全恢复，不是论文公开复现的最小清洁表面。

## D. DOI 操作

Zenodo draft 创建后可先 Reserve DOI。拿到 DOI 后，把 DOI 填入：

- manuscript Data and code availability；
- GitHub README；
- CITATION.cff；
- Zenodo / GitHub release metadata。

之后 Zenodo 可以发布新版本并建立版本间关联，因此 DOI 本身不需要成为当前科研冻结的阻塞项。

## E. Double-anonymous 注意事项

IOP 允许作者在 double-anonymous review 的同时公开 preprint / repository，但公开 GitHub/Zenodo 会使审稿人通过题名或代码更容易推断作者身份。IOP 的政策并不禁止这种早期公开，但匿名性不能得到绝对保证。

因此二选一即可：

1. 如果你重视最大限度的 double-anonymous 隐匿性：先提交匿名稿，公开 GitHub/Zenodo 可延后；
2. 如果你更重视立即得到永久 DOI 和公开复现：可以先发布 GitHub/Zenodo，但要接受题名检索可能使作者身份变得可发现。

这不是科研完整性问题，而是投稿策略选择。
