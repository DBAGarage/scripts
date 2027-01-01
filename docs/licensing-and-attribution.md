# Licensing and attribution

DBA Garage scripts are shared under the MIT license, which is the license in the [LICENSE](../LICENSE) file. This page explains what that means when you contribute, how to credit other people's work, and which licenses can't be used here. Read it before you submit a script that you didn't write entirely yourself.

## What you agree to when you contribute

When you submit a script, you're offering it under the same MIT license as the rest of the repository. That is often called inbound equals outbound, and it means that people who use the repository get your script on the same terms as every other script. You keep the copyright in your own work. There is no contributor license agreement to sign, and nothing is transferred to the project.

The pull request form asks you to confirm three things, because the project can only publish what you have the right to share.

- You wrote the script, or you have the right to submit it under the MIT license.
- It doesn't contain confidential or proprietary material that belongs to your employer, a client or anyone else. Scripts, table names, server names and business logic written for a job are often owned by the company, so check if you aren't sure.
- Anything adapted from elsewhere is credited in the header.

If you aren't sure about the second point, ask your employer before you submit. The project can't check it for you, and it can't un-publish something once it's in the history.

## Crediting other people's work

If your script is adapted from a blog post, a GitHub repository, a forum answer or a colleague's script, say so. Put a link or a name in the Original source field of the header, and the license of the original in the Original license field. It's the right thing to do for the author, and it lets a reviewer check that the license allows it.

Adapted means that you started from someone's code and changed it, and also that you followed its structure closely. A query that you worked out from reading documentation, or from a description, is your own work. The line is blurry, so if you hesitate, credit the source. Nobody minds being credited too generously.

Copying something that has no visible license is the same as copying something with all rights reserved, and the answer is that you can't publish it here without the author's permission.

## Licenses that can't be used

The MIT license is very permissive, so anything that is published under it has to be free of stricter terms. A script can't be added if its original license or terms say any of the following.

- It is under the GPL, the AGPL or the LGPL, or another license that requires derived work to use the same license. Mixing it in would change the terms for the whole repository.
- It says all rights reserved, no redistribution, internal use only, or confidential.
- It is limited to non-commercial use, or to use with one particular product.
- It comes from a paid product, a vendor's support material, or a course with terms that don't allow sharing.

The automated check rejects a few of these when it sees them in the Original license field, but it can't read the terms for you. If the original has a permissive license, such as MIT, BSD or Apache 2.0, you can go ahead, and a short note is enough. If you're unsure, leave the script out and open an issue to talk it over, because a maintainer would rather answer a question than remove a script later.

## For maintainers

Before merging an adapted script, open the source, check the license yourself, and check that the header names both. Don't accept a script on the author's word alone when the source is available. If an existing script turns out to have a problem, remove it, say why in the pull request, and remember that Git history still holds the earlier version.

The copyright line in the LICENSE file names DBAGarage as the holder. The [launch checklist](launch-checklist.md) records that this needs confirming by the owner before the repository goes public, including whether contributors keep their own copyright, which is the approach described on this page.

## Trademarks and other notices

SQL Server, PostgreSQL and the tools named in this repository are trademarks of their owners. Naming a product to say what a script works with is fine. The repository isn't affiliated with or endorsed by any vendor.
