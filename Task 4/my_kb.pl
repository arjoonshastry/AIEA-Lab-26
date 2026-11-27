prereq(geometry, algebra1).
prereq(algebra2, geometry).
prereq(precalculus, algebra2).
prereq(calculus_ab, precalculus).

prereq(chemistry, biology).
prereq(chemistry, algebra1).

prereq(computer_programming_java, algebra1).
prereq(ap_cs_a, computer_programming_java).
prereq(ap_cs_a, algebra2).

math(algebra1).
math(geometry).
math(algebra2).
math(precalculus).
math(calculus_ab).

science(biology).
science(chemistry).

computer_science(computer_programming_java).
computer_science(ap_cs_a).

completed(alex, algebra1).
completed(alex, geometry).
completed(alex, biology).

ready_for(Student, Course) :-
    prereq(Course, Required),
    completed(Student, Required).

needs(Course, Earlier) :-
    prereq(Course, Earlier).
needs(Course, Earlier) :-
    prereq(Course, Middle),
    needs(Middle, Earlier).

same_department(X, Y) :- math(X), math(Y).
same_department(X, Y) :- science(X), science(Y).
same_department(X, Y) :- computer_science(X), computer_science(Y).

% --- Example Queries ---
% ?- prereq(algebra2, X).        % What must you finish before Algebra 2?
% ?- ready_for(alex, algebra2).  % Is Alex ready for Algebra 2?  (true)
% ?- needs(calculus_ab, X).      % Everything Calculus AB depends on, directly or not
% ?- needs(calculus_ab, algebra1). % true -- Prolog figured this out on its own!
% ?- math(X).                    % List every math course
% ?- same_department(geometry, calculus_ab). % Same dept?  (true)