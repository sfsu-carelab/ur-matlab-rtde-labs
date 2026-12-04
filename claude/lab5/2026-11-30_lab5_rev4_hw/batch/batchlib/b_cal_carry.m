function b_cal_carry(ur, st, from, to)
%B_CAL_CARRY  From the imaging pose: grasp the block at spot "from", carry it to spot "to", release,
%   and stay there with the fingers open around the block (the next touch pose).
    T = 5; t = tic;
    b_moveC(ur, [st.ori st.spots(from, :) st.zUp],    T);
    b_moveC(ur, [st.ori st.spots(from, :) st.zGrasp], T);
    b_grip(ur, 'grip', 0.5);
    b_moveC(ur, [st.ori st.spots(from, :) st.zUp],    T);
    b_moveC(ur, [st.ori st.spots(to, :)   st.zUp],    T);
    b_moveC(ur, [st.ori st.spots(to, :)   st.zGrasp], T);
    b_grip(ur, 'release', 0.5);
    fprintf('[carry %d -> %d] done in %.1f s\n', from, to, toc(t));
end
