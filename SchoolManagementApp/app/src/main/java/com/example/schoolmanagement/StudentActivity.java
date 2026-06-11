package com.example.schoolmanagement;

import android.database.Cursor;
import android.os.Bundle;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ListView;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import com.example.schoolmanagement.database.DatabaseHelper;
import java.util.ArrayList;

public class StudentActivity extends AppCompatActivity {

    DatabaseHelper db;
    EditText name, regno, dept;
    Button addBtn;
    ListView studentList;
    ArrayList<String> listItem;
    ArrayAdapter adapter;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_student);

        db = new DatabaseHelper(this);

        name = findViewById(R.id.studentName);
        regno = findViewById(R.id.regNo);
        dept = findViewById(R.id.department);
        addBtn = findViewById(R.id.addStudentBtn);
        studentList = findViewById(R.id.studentListView);

        listItem = new ArrayList<>();
        viewData();

        addBtn.setOnClickListener(v -> {
            String studentName = name.getText().toString();
            String studentReg = regno.getText().toString();
            String studentDept = dept.getText().toString();

            if (!studentName.isEmpty() && !studentReg.isEmpty() && !studentDept.isEmpty()) {
                if (db.addStudent(studentName, studentReg, studentDept)) {
                    Toast.makeText(this, "Student Added", Toast.LENGTH_SHORT).show();
                    name.setText("");
                    regno.setText("");
                    dept.setText("");
                    listItem.clear();
                    viewData();
                } else {
                    Toast.makeText(this, "Failed to Add", Toast.LENGTH_SHORT).show();
                }
            } else {
                Toast.makeText(this, "Fill all fields", Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void viewData() {
        Cursor cursor = db.getAllStudents();
        if (cursor.getCount() == 0) {
            Toast.makeText(this, "No students found", Toast.LENGTH_SHORT).show();
        } else {
            while (cursor.moveToNext()) {
                listItem.add(cursor.getString(1) + " (" + cursor.getString(2) + ")");
            }
            adapter = new ArrayAdapter<>(this, android.R.layout.simple_list_item_1, listItem);
            studentList.setAdapter(adapter);
        }
    }
}
