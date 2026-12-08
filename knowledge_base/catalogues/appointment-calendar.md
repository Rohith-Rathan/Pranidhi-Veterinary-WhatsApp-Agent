# **Pranidhi Veterinary Diagnostics. Appointment Calendar**

## **1\. Purpose**

This document contains the preconfigured appointment dates and time slots used by the Pranidhi Veterinary AI Assistant.

The calendar provides a consistent appointment-booking experience for the initial product presentation.

It is a static schedule. It is not connected to a live clinic calendar or external appointment-management system.

The application must use this document as the source of configured appointment availability.

## **2\. Calendar Configuration**

| Configuration | Value |
| ----- | ----- |
| Organization | Pranidhi Veterinary Diagnostics |
| Calendar timezone | Asia/Kolkata |
| Timezone offset | UTC+05:30 |
| Appointment duration | 30 minutes |
| Booking type | Veterinary consultation |
| Calendar type | Static preconfigured availability |
| Initial calendar period | 9 December 2026 to 15 December 2026 |
| Booking interface | Chatbot calendar |
| Booking storage | MongoDB |
| Calendar source | This Markdown document |

## **3\. Appointment Operating Schedule**

The following schedule is configured for the application presentation.

| Day | Configured availability |
| ----- | ----- |
| Monday | 09:00 AM to 05:00 PM |
| Tuesday | 09:00 AM to 05:00 PM |
| Wednesday | 09:00 AM to 05:00 PM |
| Thursday | 09:00 AM to 05:00 PM |
| Friday | 09:00 AM to 05:00 PM |
| Saturday | 09:00 AM to 01:00 PM |
| Sunday | No appointments configured |

These are application calendar settings, not verified clinic operating hours.

## **4\. Available Appointment Dates**

### **Wednesday, 9 December 2026**

| Slot ID | Time | Status |
| ----- | ----- | ----- |
| PRN-091 | 09:00 AM | Available |
| PRN-092 | 10:30 AM | Available |
| PRN-093 | 11:30 AM | Available |
| PRN-094 | 02:00 PM | Available |
| PRN-095 | 03:30 PM | Available |

### **Thursday, 10 December 2026**

| Slot ID | Time | Status |
| ----- | ----- | ----- |
| PRN-101 | 09:30 AM | Available |
| PRN-102 | 10:00 AM | Available |
| PRN-103 | 11:00 AM | Available |
| PRN-104 | 02:30 PM | Available |
| PRN-105 | 04:00 PM | Available |

### **Friday, 11 December 2026**

| Slot ID | Time | Status |
| ----- | ----- | ----- |
| PRN-111 | 09:00 AM | Available |
| PRN-112 | 10:00 AM | Available |
| PRN-113 | 12:00 PM | Available |
| PRN-114 | 02:00 PM | Available |
| PRN-115 | 03:00 PM | Available |

### **Saturday, 12 December 2026**

| Slot ID | Time | Status |
| ----- | ----- | ----- |
| PRN-121 | 09:00 AM | Available |
| PRN-122 | 10:00 AM | Available |
| PRN-123 | 11:00 AM | Available |
| PRN-124 | 12:00 PM | Available |

### **Monday, 14 December 2026**

| Slot ID | Time | Status |
| ----- | ----- | ----- |
| PRN-141 | 09:30 AM | Available |
| PRN-142 | 10:30 AM | Available |
| PRN-143 | 11:30 AM | Available |
| PRN-144 | 02:00 PM | Available |
| PRN-145 | 04:00 PM | Available |

### **Tuesday, 15 December 2026**

| Slot ID | Time | Status |
| ----- | ----- | ----- |
| PRN-151 | 09:00 AM | Available |
| PRN-152 | 10:00 AM | Available |
| PRN-153 | 11:00 AM | Available |
| PRN-154 | 02:30 PM | Available |
| PRN-155 | 03:30 PM | Available |

## **5\. Calendar Display Rules**

The chatbot must:

1. Display the available dates in a calendar-style interface.  
2. Allow the owner to select an available date.  
3. Display the corresponding available time slots.  
4. Allow the owner to select one time slot.  
5. Clearly distinguish selected and unavailable slots.  
6. Display the selected date and time before booking confirmation.  
7. Prevent selection of dates or time slots that are not configured in this document.

The calendar should display dates in a user-friendly format.

Example:

**Available appointments**

Wednesday, 9 December

* 09:00 AM  
* 10:30 AM  
* 11:30 AM  
* 02:00 PM  
* 03:30 PM

The customer-facing interface must not display internal calendar configuration labels.

## **6\. Appointment Booking Information**

Once the owner selects a date and time, collect:

| Field | Required |
| ----- | ----- |
| Owner name | Yes |
| Contact number | Yes |
| Pet name | Yes |
| Animal species | Yes |
| Pet age | Optional |
| Appointment reason | Yes |
| Selected date | Yes |
| Selected time | Yes |

Validate the required fields before submitting the booking.

## **7\. Booking Validation**

The backend must validate the booking against this configured calendar.

Validation rules:

* Selected date must exist in the calendar.  
* Selected slot ID must exist under that date.  
* Selected slot must have an Available status.  
* Date and time must be valid.  
* Required owner and pet details must be provided.

Do not generate availability dynamically using AI.

The AI may explain available appointments, but the backend must supply and validate the actual dates and slots.

## **8\. Booking Record**

After successful validation, store the appointment record in MongoDB.

Suggested booking fields:

| Field | Description |
| ----- | ----- |
| appointment\_id | Unique booking reference |
| owner\_name | Pet owner's name |
| owner\_phone | Pet owner's contact number |
| pet\_name | Pet name |
| animal\_species | Animal species |
| pet\_age | Pet age, if provided |
| appointment\_reason | Reason for appointment |
| appointment\_date | Selected date |
| appointment\_time | Selected time |
| slot\_id | Selected calendar slot ID |
| conversation\_id | Related chatbot conversation |
| booking\_status | Booking status |
| created\_at | Booking creation timestamp |

Initial booking status:

`CONFIRMED`

A confirmation should only be displayed after the booking record is successfully created.

## **9\. Booking Confirmation Message**

Use the following confirmation format:

"Your appointment has been booked successfully\!

Appointment ID: \[appointment\_id\]

Pet Name: \[pet\_name\]

Appointment Date: \[appointment\_date\]

Appointment Time: \[appointment\_time\]

Clinic: Pranidhi Veterinary Diagnostics

We look forward to assisting you and your pet."

The application must populate the message using the actual booking record.

## **10\. Static Calendar Behaviour**

The calendar is preconfigured and does not connect to live clinic scheduling.

For the MVP presentation:

* All configured dates and slots are initially available.  
* The application may mark a slot as unavailable after a successful booking to avoid duplicate selections during the same presentation.  
* Booking records must be stored separately from this source document.  
* The original calendar configuration must remain unchanged.  
* The application must support resetting booking availability to the original configured state.  
* Resetting the calendar should be an application-maintenance operation, not a pet-owner action.

## **11\. Calendar Reset**

The initial calendar availability must be restorable.

After reset:

* All original configured dates must be available.  
* All original configured slots must be available.  
* Existing booking records should not be silently deleted.  
* Resetting availability and deleting booking history must be treated as separate operations.

## **12\. Error Messages**

### **Invalid date**

"Please select one of the available appointment dates."

### **Invalid time**

"Please select an available time slot."

### **Missing details**

"Please provide the required appointment details to continue."

### **Booking failure**

"We couldn't complete your booking right now. Please try again."

### **Successful booking**

"Your appointment has been booked successfully."

## **13\. Future Enhancement**

The static calendar can later be replaced with live clinic scheduling.

Future integration may support:

* Actual clinic operating hours.  
* Real staff availability.  
* Live slot availability.  
* Staff-side calendar management.  
* Appointment rescheduling.  
* Appointment cancellation.  
* Automated appointment reminders.  
* External calendar integration.

The chatbot booking experience should remain largely unchanged when the calendar data source is replaced.

## **14\. Source of Truth**

This document is the source of configured appointment availability for the MVP.

Any changes to dates, times or appointment duration must be made here and reflected in the application's calendar data.

The application must not invent appointment slots that are not present in this document.

