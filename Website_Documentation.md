# Website Structure Documentation

This document provides comprehensive documentation of the website structures based on the mind maps created from Figma designs.

## Table of Contents
1. [Growth Gatherings Website](#growth-gatherings-website)
2. [The World Federation Website](#the-world-federation-website)
3. [User Module Details](#user-module-details)
4. [System Architecture](#system-architecture)

---

## Growth Gatherings Website

### Overview
Growth Gatherings is a platform focused on building organizational culture through genuine human connections and continuous growth.

### Site Structure

```mermaid
graph TD
    A[Growth Gatherings] --> B[Header]
    A --> C[Main Content]
    A --> D[Footer]
    
    B --> B1[Top Bar]
    B --> B2[Logo]
    B --> B3[Navigation Links]
    
    B1 --> B1a[Social Media Icons]
    B1 --> B1b[Contact Info]
    
    B3 --> B3a[Home]
    B3 --> B3b[About]
    B3 --> B3c[Resources]
    B3 --> B3d[Events]
    B3 --> B3e[Get in Touch]
    
    C --> C1[Hero Section]
    C --> C2[About Us]
    C --> C3[Core Elements]
    C --> C4[Transformation Section]
    C --> C5[FAQ Section]
    C --> C6[Testimonials]
    C --> C7[Join Growth Gatherings]
    
    D --> D1[Logo]
    D --> D2[Footer Links]
    D --> D3[Social Media Icons]
    D --> D4[Copyright]
```

### Header Components

#### Top Bar
- **Social Media Icons**: Facebook, Twitter, Instagram, LinkedIn
- **Contact Info**: 
  - Phone: +971581346747
  - Email: support@growthgatherings.com

#### Navigation Structure
1. **Home**: Main landing page
2. **About**: 
   - About Growth Gatherings
   - Why It Matters
   - Our Approach
   - The Growth Experience
   - Coaching with Fariha Salahuddin
   - Success Stories
3. **Resources**:
   - Watch & Learn (Mindset, Career Resilience, Longevity Planning, Leadership Development, C-Suite)
   - Books & Reading
   - Community Highlights
4. **Events**:
   - Featured Stories
   - Upcoming Events
   - Past Events
5. **Get in Touch**: FAQs and contact form

### Main Content Sections

#### Hero Section
- **Title**: Growth Gatherings
- **Subtitle**: A safe place to grow
- **CTA Button**: Your Growth Journey Starts Here

#### Core Elements
The platform offers six key growth components:

1. **Growth Cards**: Direction through reflection and accountability
2. **Growth Playbook**: Purpose through guided progress
3. **Growth Sessions**: Empowerment through coaching and mentoring
4. **Growth Community**: Belonging in action
5. **Growth Circles**: Where connection sparks growth
6. **Growth Feedback**: Clarity through reflection and feedback

#### Transformation Benefits

```mermaid
graph LR
    subgraph Organizations
        O1[Build High-Impact Culture]
        O2[Boost Engagement]
        O3[Empower Leaders]
        O4[Use Insights for People Development]
    end
    
    subgraph Members
        M1[Clarity and Direction]
        M2[Growth and Development]
        M3[Supportive Community]
        M4[Belong & Celebrate Progress]
    end
    
    subgraph Coaches & Mentors
        C1[Strengthen Leadership Confidence]
        C2[Earn Recognition]
        C3[Learn and Inspire Others]
        C4[Leave a Legacy]
    end
```

---

## The World Federation Website

### Overview
The World Federation is a membership-based platform with user authentication and profile management.

### User Flow

```mermaid
flowchart TD
    A[Login Page] --> B{Authentication}
    B -->|Success| C[Home Dashboard]
    B -->|Requires OTP| D[OTP Verification]
    D --> C
    
    C --> E[User Profile]
    C --> F[Virtual Card]
    C --> G[Family Mapping]
    C --> H[My Forms]
    
    E --> E1[Profile Information]
    E --> E2[Update Profile]
    
    F --> F1[View Card]
    F --> F2[Download Card]
    F --> F3[Edit Card Details]
```

### Login Form Structure

#### Authentication Components
- **Logo Images**: The World Federation Logo, Secondary Logo
- **Form Fields**: Username/Email, Password
- **Buttons**: Login
- **Links**: Forgot Password?, Sign Up Now

#### OTP Verification
- **Delivery Methods**: Authenticator App, Email
- **Action**: Send OTP

### Home Dashboard

#### Header Navigation
- **Navigation Links**: Home, Profile, Virtual Card, Family Mapping, My Forms
- **Language Selector**: English
- **User Avatar**: Profile image
- **Logout Button**: Session termination

#### User Information Panel
- **Profile Image**: User avatar
- **Welcome Message**: Personalized greeting
- **User Name**: Hussain Ali Rawjani
- **Badges**: Verified Member, Admin

#### Main Content Widgets
1. **Profile Status**: 
   - Status: Under Review
   - Action: View Full Data
2. **Virtual Card**:
   - Status: Pending Approval
   - Action: View Full Data
3. **Family Tree Summary**:
   - Members: 3 linked
   - Action: View Full Data

---

## User Module Details

### Profile Management

#### Profile Information Form
```mermaid
graph TD
    A[Profile Management] --> B[Personal Information]
    A --> C[Contact Information]
    A --> D[Location Information]
    A --> E[Actions]
    
    B --> B1[First Name]
    B --> B2[Middle Name]
    B --> B3[Last Name]
    B --> B4[Date of Birth]
    
    C --> C1[Email Address]
    C --> C2[Phone Number]
    
    D --> D1[Country of Birth]
    D --> D2[State of Birth]
    D --> D3[City of Birth]
    D --> D4[Country of Residence]
    D --> D5[State of Residence]
    D --> D6[City of Residence]
    D --> D7[Your Address]
    
    E --> E1[Upload Picture]
    E --> E2[Save Changes]
    E --> E3[Logout]
```

#### User Status Indicators
- **Verified Member Status**: Authentication verification
- **Admin Badge**: Administrative privileges

### Virtual Card System

#### Card Overview
- **Member Name**: Hussain Ali Rawjani
- **Status**: Approved
- **Card Validity**: 13-May-2029

#### Card Actions
1. **Download Virtual Card**: Digital copy export
2. **View Virtual Card**: Display card details
3. **Edit Card Details**: Update information

#### Update Card Form Fields
- **Your Name**: Full legal name
- **Phone Number**: Contact number
- **Address**: Residential address
- **Update Card**: Save changes button

---

## System Architecture

### Technology Stack
- **Frontend**: Web-based interface
- **Authentication**: Multi-factor (Password + OTP)
- **User Management**: Profile and virtual card system
- **Data Structure**: Hierarchical family mapping

### Security Features
1. **Multi-Factor Authentication**: Password + OTP verification
2. **Role-Based Access**: Admin and member roles
3. **Profile Verification**: Status-based access control
4. **Session Management**: Secure logout functionality

### User Experience Flow

```mermaid
journey
    title User Journey Through The World Federation Platform
    section Authentication
      Login Form: 3: User
      OTP Verification: 4: User
      Access Granted: 5: User
    section Dashboard
      View Profile Status: 4: User
      Check Virtual Card: 4: User
      Review Family Tree: 4: User
    section Profile Management
      Update Information: 3: User
      Upload Photo: 3: User
      Save Changes: 5: User
```

### Data Relationships

```mermaid
erDiagram
    USER {
        string username
        string email
        string phone
        string first_name
        string last_name
        date date_of_birth
        string address
        boolean is_verified
        boolean is_admin
        string profile_image
    }
    
    VIRTUAL_CARD {
        int user_id
        string member_name
        string status
        date validity_date
        string phone
        string address
    }
    
    FAMILY_MAPPING {
        int user_id
        int family_member_id
        string relationship
        date linked_date
    }
    
    USER ||--o{ VIRTUAL_CARD : has
    USER ||--o{ FAMILY_MAPPING : links
```

---

## Conclusion

This documentation provides a comprehensive overview of two distinct website structures:

1. **Growth Gatherings**: A corporate development platform focused on organizational growth and community building
2. **The World Federation**: A membership management system with robust authentication and profile management

Both systems demonstrate different approaches to user engagement, with Growth Gatherings emphasizing community and development resources, while The World Federation focuses on secure member management and virtual identity systems.

The mind maps have been successfully converted into structured markdown documentation with visual diagrams using Mermaid syntax for better understanding and implementation reference.
