# HOME — Product Vision and Initial Scope

## 1. Product name

**HOME — Home Ownership, Maintenance & Enhancement**

## 2. Purpose of this document

This document defines the product vision, intended users, functional scope, product principles, initial-release boundaries, and longer-term direction for HOME.

It deliberately avoids selecting a technical architecture, programming language, hosting platform, or implementation stack.

## 3. Product vision

HOME is a personal application for organizing the maintenance and improvement of a house and its surrounding property.

It gives homeowners one dedicated place to:

- Understand what work is coming
- Plan maintenance and improvement projects
- Track recurring responsibilities
- Store relevant property documentation
- Manage useful tools and equipment
- Document completed work
- Preserve the maintenance history of the home

Over time, HOME should become an AI-assisted source of knowledge about the property. Its assistant should understand the house, its documentation, previous and planned work, household members, and available equipment well enough to provide relevant planning advice.

## 4. Target user and property

The initial product is intended for:

- One homeowner or household
- One house
- One surrounding property
- A small number of predefined household members

A household may include multiple people, such as the homeowner and their spouse. These people can be assigned to work and recorded as having performed completed work.

HOME is not initially intended for:

- Landlords
- Tenants
- Apartment complexes
- Housing cooperatives
- Commercial property managers
- Contractors managing customers
- Organizations managing multiple properties

## 5. Problem statement

Owning a house involves many recurring and one-off responsibilities. These responsibilities are easily forgotten, scattered across calendars and notes, or remembered only when something goes wrong.

General calendars and task managers do not adequately represent:

- Calendar-based recurring property maintenance
- Improvement projects with subtasks
- Property areas and building components
- Tools and equipment available for work
- Property reports and technical documentation
- Photographs, documents, instructions, and costs
- The long-term history of work performed
- The context required for useful AI-assisted planning

HOME should make this information structured and useful without becoming a complex professional property-management system.

## 6. Product goals

HOME should enable a homeowner to:

1. Record recurring and one-off maintenance.
2. Plan and track home-improvement projects.
3. Capture unplanned ideas in a wishlist or backlog.
4. See upcoming, overdue, active, and unscheduled work.
5. Organize work by practical areas of the house and property.
6. Track tools and equipment available for performing work.
7. Store property reports and other house documentation.
8. Record important facts about the house and its construction.
9. Document completed work, including its actual cost.
10. Preserve an editable history of completed and skipped work.
11. Keep property data and documents automatically backed up.
12. Structure information so it can later be used by an AI assistant.

## 7. Product principles

### 7.1 Simple by default

Creating a useful item should require only a small amount of information. Additional fields should be available when relevant without making ordinary tasks burdensome.

### 7.2 Calendar-anchored maintenance

Recurring maintenance remains tied to its intended calendar date. Completing an occurrence early or late does not shift future occurrences.

For example, annual maintenance scheduled for August 1 remains scheduled for August 1 each year, even if one occurrence is completed later in August.

### 7.3 Structured but flexible

HOME should provide useful predefined organization while allowing the homeowner to adapt property areas, categories, household members, and equipment to their home.

### 7.4 History belongs to the property

Completed and skipped work should remain available as part of the property’s history. Historical records remain editable so missing notes, photographs, documents, costs, or corrections can be added later.

### 7.5 Original sources remain available

Important property facts may come from reports or other uploaded documents. The original source should remain available so extracted information and AI-generated interpretations can be verified.

### 7.6 AI-ready from the beginning

Property data should be stored in a structured, understandable form that can later be supplied as context to an AI assistant. AI functionality should not depend on reconstructing essential context from loosely organized notes.

### 7.7 Minimal, elegant, modern interface

HOME should look and feel calm, minimal, elegant, and modern. The interface favors clean layouts, generous whitespace, clear typography, and a small, consistent visual language over dense, cluttered, or dated designs. It deliberately avoids a heavy, “Windows 98” aesthetic. Visual restraint supports the product’s “simple by default” principle: the interface should feel effortless, not busy.

## 8. Core product concepts

### 8.1 Household

HOME represents a single household.

The household can contain predefined people. These people are records within HOME and are not necessarily separate user accounts.

A household member can be selected as:

- The person responsible for planned work
- A participant in a project
- The person who performed completed work

Using predefined people avoids inconsistent or misspelled names.

### 8.2 Property profile

HOME represents one house and its surrounding property.

The property profile can contain relevant contextual information such as:

- Property description
- Address or location
- House type
- Construction year
- Construction methods
- Construction materials
- Roof solution
- Foundation and drainage information
- Exterior construction
- Heating systems
- Electrical systems
- Plumbing systems
- Ventilation systems
- Renovations and known changes
- Installation or replacement dates
- Known problems or limitations
- General property notes

Most property information is optional. The profile should become richer over time as the homeowner adds knowledge.

### 8.3 Property areas

Work, documents, equipment, and condition information can be associated with broad, practical areas.

HOME should not require a highly detailed model of every individual room.

Suggested starting areas include:

- Wet rooms
- Kitchen
- Living areas
- Bedrooms
- Building exterior
- Roof and drainage
- Foundation
- Technical systems
- Garage and storage
- Garden and grounds
- Whole property or general

Property areas should be customizable because houses and properties differ.

## 9. Property knowledge base and documentation

### 9.1 Property document library

HOME should provide a central document library for the house and property.

The homeowner should be able to upload documents such as:

- Condition reports
- Appraisal reports
- Norwegian tilstandsrapporter or takstrapporter
- Purchase documentation
- Building drawings
- Renovation documentation
- Inspection reports
- Technical descriptions
- Certificates and approvals
- Relevant photographs
- Other house or property documentation

These documents belong to the property itself rather than to an individual maintenance item.

### 9.2 Document information

A property document can contain:

- Title
- Document type
- Document date
- Description
- Related property areas or building components
- Uploaded file
- Optional notes

Documents must be included in the application’s automatic backup.

### 9.3 Property condition information

HOME should support recording information about individual areas or components of the property.

This can include:

- Building component or property area
- Approximate age
- Condition grade or score
- Observed defects
- Recommended action
- Expected remaining lifetime, when available
- Assessment date
- Source document
- Source page
- Additional notes

This is especially relevant for condition reports that assign age or condition grades to different parts of a house.

The initial product includes a manual action to convert a recorded finding into:

- A maintenance item
- An enhancement project
- A wishlist item
- A note associated with a property area

This conversion pre-fills a new item from the finding (for example title, description, related property area, recommended action, and a suggested date derived from expected remaining lifetime) and keeps a link back to the finding and its source document, so traceability is preserved.

Automatic document analysis is not required initially. The conversion is a manual action; findings are entered by hand while the original document is preserved for future AI-assisted analysis.

## 10. Work model

HOME primarily distinguishes between two kinds of work:

### 10.1 Maintenance

Work intended to preserve, inspect, service, clean, or repair the house and property.

Maintenance can be:

- One-off
- Recurring

### 10.2 Enhancement

Work intended to improve, alter, or add something to the house or property.

An enhancement may begin as a wishlist idea, move into the backlog, and later become a planned project.

### 10.3 Wishlist and backlog

A wishlist item is something the homeowner may want to do but has not committed to.

A wishlist item:

- Does not require a start date
- Can contain a description
- Can have an estimated cost
- Can have a priority
- Can contain attachments and notes
- Can later become a backlog item or planned project

A backlog item represents accepted work that has not yet been scheduled.

## 11. Work-item information

### 11.1 Core fields

A basic work item should contain:

- Title
- Work kind: maintenance or enhancement
- Status
- Property area or category

### 11.2 Scheduling fields

When applicable, a work item can contain:

- Expected start date
- Expected duration
- Recurrence rule

Expected duration describes how long the work is anticipated to take. It may be expressed in a practical unit such as hours, days, or weeks.

For example, work can begin on August 1 with an expected duration of three days.

### 11.3 Optional planning fields

A work item can also contain:

- Description
- Priority
- Estimated cost
- Instructions
- Assigned household member
- Attachments
- Notes
- Related equipment
- Related property documents
- Related property condition findings

These fields should remain optional unless they are necessary for the item’s current state.

## 12. Enhancement projects and subtasks

An enhancement project can contain subtasks.

Each subtask can be completed independently. Overall project progress is calculated from the number of completed subtasks compared with the total number of subtasks.

A project can contain:

- Expected start date
- Expected duration
- Estimated cost
- Description
- Instructions
- Notes
- Attachments
- Assigned household members
- Related equipment
- Related property documentation

Formal project milestones are not required in the initial scope.

## 13. Recurring maintenance

A recurring maintenance definition and its individual occurrences are separate concepts.

### 13.1 Recurring definition

The recurring definition determines:

- Calendar anchor
- Recurrence interval
- Expected duration
- Default description
- Default instructions
- Default priority
- Default estimated cost
- Default responsible person
- Default related equipment

Initial recurrence should support common calendar-based patterns such as:

- Monthly
- Every specified number of months
- Annual
- Every specified number of years

### 13.2 Individual occurrences

Each generated occurrence has its own:

- Expected start date
- Status
- Completion record
- Actual cost
- Notes and attachments

Completing an occurrence early or late does not change the calendar anchor for future occurrences.

Skipping one occurrence does not cancel the recurring definition or future occurrences.

## 14. Status model

### 14.1 General work and projects

General work can use the following statuses:

- **Wishlist:** An idea that has not been committed to.
- **Backlog:** Accepted work that has not been scheduled.
- **Planned:** Work with an intended schedule.
- **In progress:** Work that has begun.
- **Completed:** Work that was performed and closed.
- **Skipped:** Work that was deliberately not performed and is closed.

### 14.2 Recurring occurrences

Recurring occurrences use:

- Not started
- In progress
- Completed
- Skipped

Wishlist and backlog do not apply to individual recurring occurrences.

### 14.3 Overdue work

Overdue should be calculated automatically rather than stored as a manually selected status.

Work is overdue when its expected date has passed and it has not been completed or skipped.

### 14.4 Postponing work

Postponing should be an action rather than a permanent status.

When work is postponed:

- Its expected start date is changed
- The rescheduling is recorded in its history
- The item returns to an appropriate active status

## 15. Completing work

When work is completed, HOME records:

- Completion date
- Actual cost
- Person or people who performed the work

Actual cost is required when completing work. It can be zero when there was no direct expense.

The following completion information is optional:

- Completion notes
- Photos
- Documents
- Other attachments

Completed records remain editable.

Skipped items and occurrences remain in history and should be visibly distinguishable from completed work.

## 16. Equipment inventory

Equipment inventory is included in the initial product.

Its purpose is to describe equipment available for work, not to act as a financial, warranty, or proof-of-ownership register.

### 16.1 Basic equipment information

A minimal equipment record contains:

- Name
- Category
- Description

### 16.2 Optional equipment information

Useful optional information includes:

- Intended uses
- Capabilities
- Property area
- Condition
- Availability
- Attachments
- Notes
- Related maintenance items
- Related projects

Purchase date, receipt storage, and warranty management are not required initially.

Equipment information should be structured so a future AI assistant can determine whether the homeowner already owns an appropriate tool for proposed work.

## 17. Planning and visualization

The primary planning experience should include:

- Upcoming-work list
- Calendar view
- Maintenance backlog
- Enhancement backlog
- Wishlist
- Project timeline or Gantt-style view
- Completed-work history

Users should be able to organize or filter information by relevant dimensions such as:

- Maintenance versus enhancement
- Property area
- Status
- Date
- Assigned household member
- Priority

### 17.1 Maintenance horizon

A future experimental visualization may present upcoming work as events approaching the user along a three-dimensional roadway or horizon.

Its configurable lanes could represent:

- Maintenance and enhancement
- Property areas
- Work categories
- Other user-selected groupings

This visualization is not required for the initial release.

## 18. In-app notifications

The initial product should provide notifications and indicators inside HOME for:

- Upcoming work
- Work expected to begin soon
- Overdue work
- Active projects
- Recurring occurrences requiring attention

External notifications are not required initially.

Possible future capabilities include:

- Phone notifications
- Email reminders
- Browser notifications
- Calendar feeds
- Calendar synchronization

## 19. History and traceability

HOME should preserve a useful history of the property.

History should include:

- Completed work
- Skipped work
- Completion dates
- Actual costs
- People who performed the work
- Completion notes and attachments
- Rescheduled dates
- Changes to relevant records
- Connections to property documents and condition findings

Historical records remain editable, but important dates and changes should remain understandable after an edit.

## 20. Data safety

HOME contains long-lived information about the property and its history. Data storage must therefore be reliable from the beginning.

Automatic backup is an initial requirement and must include:

- Property information
- Work items and projects
- Recurring schedules and occurrences
- Completion history
- Equipment records
- Uploaded property documents
- Work-related attachments

The product should not treat a single browser or device as the only durable copy of the homeowner’s data.

Human-readable export is desirable but is not required initially.

## 21. AI-native direction

AI assistance is a future product capability, but AI-readiness is an initial design requirement.

With the homeowner’s permission, an AI assistant should eventually be able to use relevant HOME information as context, including:

- Property profile
- Construction year
- Construction methods and materials
- Property documentation
- Condition reports and condition scores
- Property areas and building components
- Equipment inventory
- Recurring maintenance
- Planned projects
- Wishlist and backlog items
- Previous work and completion notes
- Costs
- Attachments and instructions
- Upcoming or overlapping work

### 21.1 Example AI capabilities

The assistant could eventually:

- Help plan a garden or house improvement
- Suggest project subtasks
- Draft maintenance instructions
- Find relevant observations in a condition report
- Explain a recorded condition grade
- Suggest maintenance based on documented deficiencies
- Consider the age and construction of the house
- Identify suitable equipment already owned
- Recommend renting or buying missing equipment
- Use previous work as context
- Identify related or overlapping maintenance
- Suggest useful timing for projects
- Produce relevant cost and duration estimates

### 21.2 Source awareness

The assistant should distinguish between:

- Facts entered by the homeowner
- Information taken directly from uploaded documents
- Automatically extracted information that has not been verified
- AI-generated interpretations
- AI-generated recommendations

When an answer relies on property documentation, the assistant should identify the source document and relevant page whenever possible.

The original document must remain available for verification.

### 21.3 User control

The AI assistant should propose plans and changes for the homeowner to confirm.

It should not autonomously modify important property, scheduling, project, or historical records without approval.

### 21.4 Knowledge and skills library

HOME includes a curated library of reusable knowledge and skills about house and property maintenance and development.

This library is distinct from property-specific documentation. The property document library (Section 9) holds documents that belong to this particular house, while the knowledge and skills library holds general, reusable guidance that can apply to many houses.

The library exists to give a future AI assistant reliable, structured domain knowledge and job-specific guidance. Although the assistant itself is future functionality, the library and its structure are part of the initial product so that knowledge can be authored, organized, and maintained from the beginning. Everything about the library should be designed to remain easily compatible with later AI use.

#### 21.4.1 Purpose and boundaries

The library provides knowledge and context, not automation. A skill describes how to understand or perform a job. It does not, on its own, create, schedule, or modify work.

Skills inform the homeowner and, later, the AI assistant. Any resulting work items, projects, or changes are still created and confirmed through the normal product flows.

Library content is general and reusable. Property-specific facts remain in the property profile, condition findings, and property documents.

#### 21.4.2 Skill structure

Each skill is a self-contained folder containing:

- A primary `SKILL.md` file describing the skill: its purpose, when it applies, and the core guidance.
- Optional reference materials that support the skill, such as supporting instructions, checklists, diagrams, images, or documents. For example, a skill for building a brick wall may reference separate instructions for building a supporting drywall.

Skills are loaded on demand. Only the skills relevant to a given job or question are retrieved and used as context, rather than loading the entire library at once.

Skill content is authored in English, even though the product's user-facing interface is in Norwegian (Nynorsk). This keeps skills consistent and directly usable as AI context.

#### 21.4.3 Content sources

Library content may come from several sources, including:

- The homeowner's own writing
- Company or manufacturer instructions imported as PDF or Markdown files
- Freely available third-party material used for private, non-commercial purposes

The product is for personal use and is not sold, so freely available third-party material may be included where its terms allow private use.

#### 21.4.4 Norwegian focus

The library is oriented toward Norwegian houses, materials, climate, and building practice. It may include or reference Norwegian building documentation and standards, for example TEK (byggteknisk forskrift), as dedicated skills or supporting references.

#### 21.4.5 Managing the library

The initial product includes full management of the library:

- Create, read, update, and delete skills
- Organize skills by category and relevant property area or job type
- Add, replace, and remove a skill's reference materials
- Search and browse the library

The library must be included in the application's automatic backup (Section 20), including all skill folders and reference files.

## 22. Initial product scope

The initial product includes:

- One household
- One house and property
- Predefined household members
- Property profile
- Customizable property areas
- Property-level document library
- Basic property-document metadata
- Manual recording of important property facts
- Manual recording of condition findings
- Manual conversion of a condition finding into a work item, project, wishlist item, or note
- One-off maintenance
- Recurring maintenance
- Enhancement projects with subtasks
- Wishlist and backlog
- Equipment inventory
- Upcoming-work view
- Calendar view
- Backlog and wishlist views
- Project timeline or Gantt-style view
- Completed-work history
- In-app notifications and overdue indicators
- Work and completion attachments
- Required actual cost when completing work
- Automatic backup of data and uploaded files
- Knowledge and skills library with full create, read, update, and delete
- Folder-based skills (a `SKILL.md` plus optional references) authored in English and loaded on demand
- Structured information suitable for later AI use

## 23. Outside the initial scope

The initial product does not require:

- Multiple properties
- Rental or tenant management
- Commercial property management
- Separate access roles for household members
- Contractor contact management
- Formal project milestones
- Receipt management
- Warranty management
- Utility readings
- Emergency-information storage
- Detailed financial accounting
- External calendar synchronization
- Phone, email, or browser notifications
- Human-readable export
- Automatic property-document analysis
- Automatic extraction of condition reports
- The 3D maintenance-horizon visualization
- A fully integrated AI assistant
- Automated or AI-driven use of the knowledge and skills library (the library is authored and managed now; AI use of it comes later)

## 24. Longer-term direction

After the core maintenance workflow is dependable, HOME can expand with:

1. AI-assisted planning using property, document, history, and equipment context
2. Automatic analysis of uploaded property documentation
3. Structured extraction of condition-report findings
4. Calendar subscriptions and external notifications
5. Human-readable data export
6. More advanced equipment relationships
7. The configurable 3D maintenance-horizon visualization
8. AI assistant use of the knowledge and skills library for planning and guidance

## 25. Initial success criteria

The initial product is successful when a homeowner can:

1. Describe their house and organize it into practical property areas.
2. Upload and safely retain important property documents.
3. Create calendar-anchored recurring maintenance.
4. Create one-off maintenance and enhancement projects.
5. Divide an enhancement project into subtasks and see its progress.
6. Capture unplanned ideas without assigning dates.
7. Record tools and equipment available for future work.
8. See upcoming, active, overdue, and unscheduled work.
9. Complete or skip work while preserving its history.
10. Record who performed completed work and what it actually cost.
11. Attach useful photographs, notes, and documents.
12. Trust that the application automatically backs up its information.
13. Build a structured property knowledge base that a future AI assistant can use.

The first priority is a simple, trustworthy application that helps a household understand what needs attention, plan the work, and preserve the evolving history and knowledge of its home.
