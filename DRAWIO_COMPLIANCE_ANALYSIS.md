# DrawIO Files Compliance Analysis

## **Complete Entity Requirements from DrawIO Files**

Based on comprehensive analysis of all drawio files, here are the exact field requirements:

### **1. BaseEntity (Base Class)**
- `+str id`
- `+str type` 
- `+datetime created_at`
- `+datetime updated_at`

### **2. User Entity**
- `+UserType user_type`
- `+str name`
- `+str email`
- `+str phone`
- `+bool is_active`
- `+str hostel_id`
- `+str room_number`
- `+str bed_number`
- `+date check_in_date`

### **3. Student Entity (Separate from User)**
- `+str student_id`
- `+str hostel_code`
- `+str name`
- `+str email`
- `+str phone`
- `+str room_number`
- `+str bed_number`
- `+date check_in_date`
- `+str blood_group`
- `+str guardian_name`
- `+str guardian_phone`
- `+str status`

### **4. Admin Entity**
- `+str name`
- `+str email`
- `+str phone`
- `+str role`
- `+str status`
- `+str hostel_id`
- `+datetime last_login`
- `+List permissions`

### **5. Supervisor Entity**
- `+str supervisor_name`
- `+str supervisor_email`
- `+str supervisor_phone`
- `+str employee_id`
- `+str role`
- `+str department`
- `+str access_level`
- `+str permissions`
- `+str status`
- `+str invitation_status`

### **6. Hostel Entity**
- `+str hostel_name`
- `+str description`
- `+str address`
- `+HostelType hostel_type`
- `+str contact_email`
- `+str contact_phone`
- `+str amenities`
- `+str rules`
- `+time check_in_time`
- `+time check_out_time`
- `+int total_beds`
- `+int occupancy`
- `+float revenue`
- `+str status`
- `+str visibility`
- `+bool featured`
- `+bool is_favorite`
- `+datetime last_accessed`
- `+int booking_requests`
- `+int complaints`
- `+int maintenance_requests`

### **7. Room Entity**
- `+str hostel_id`
- `+str room_number`
- `+RoomType room_type`
- `+int room_capacity`
- `+float monthly_price`
- `+float quarterly_price`
- `+float annual_price`
- `+int availability`
- `+str amenities`
- `+MaintenanceStatus maintenance_status`

### **8. Bed Entity**
- `+str hostel_id`
- `+str room_number`
- `+str bed_number`
- `+BedStatus bed_status`
- `+float monthly_price`
- `+float quarterly_price`
- `+float annual_price`

### **9. Booking Entity**
- `+str hostel_id`
- `+str visitor_name`
- `+str visitor_email`
- `+str visitor_phone`
- `+RoomType room_type`
- `+date check_in_date`
- `+int duration`
- `+str special_requirements`
- `+float advance_payment`
- `+str status`

### **10. Payment Entity**
- `+str student_id`
- `+float fee_amount`
- `+PaymentStatus payment_status`
- `+date payment_due_date`
- `+str transaction_id`
- `+PaymentMethod payment_method`

### **11. Complaint Entity**
- `+str student_id`
- `+str complaint_title`
- `+str complaint_description`
- `+ComplaintCategory complaint_category`
- `+ComplaintStatus complaint_status`
- `+str complaint_photos`
- `+str priority`

### **12. Notice Entity**
- `+str notice_title`
- `+str notice_content`
- `+NoticeType notice_type`
- `+bool is_urgent`
- `+str target_audience`

### **13. LeaveApplication Entity**
- `+str student_id`
- `+date leave_start_date`
- `+date leave_end_date`
- `+str leave_reason`
- `+LeaveStatus leave_status`
- `+str emergency_contact`

### **14. Review Entity**
- `+str student_id`
- `+int review_rating`
- `+str review_text`
- `+ReviewCategory review_category`

### **15. Referral Entity**
- `+str referrer_id`
- `+str referred_email`
- `+str referred_phone`
- `+str referral_code`
- `+str status`
- `+float reward_amount`
- `+datetime completed_at`

## **Key Observations:**

1. **Student is separate from User** - DrawIO shows Student as a distinct entity, not just a User type
2. **Field naming is specific** - Uses exact field names like `student_id`, `hostel_code`, etc.
3. **Payment uses student_id** - Not user_id as in current implementation
4. **Complaint uses student_id** - Not user_id as in current implementation
5. **Supervisor has detailed fields** - More specific than current implementation
6. **Hostel has comprehensive metrics** - booking_requests, complaints, maintenance_requests counters

## **Compliance Status:**
❌ **CURRENT IMPLEMENTATION DOES NOT MATCH DRAWIO EXACTLY**

The current backend uses a unified User model with user_type field, while DrawIO specifies separate entities for Student, Admin, Supervisor with their own specific fields.