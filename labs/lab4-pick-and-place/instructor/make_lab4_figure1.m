function make_lab4_figure1()
%MAKE_LAB4_FIGURE1  Draw Figure 1 of the Lab 4 manual: an example ready position.
%
%   make_lab4_figure1()
%
%   INPUT:  none
%   OUTPUT: none returned. Writes figure1_ready.png next to this file.
%
%   Side view of a UR3e at the Teach Pendant joint angles theta_hw below,
%   computed with the Lab 3 screw model (theta_screw = theta_hw - theta_home).
    theta_hw = [0 -80 -80 -110 90 0];
    L = [0.15185 0.24355 0.2132 0.13105 0.08535 0.0921];   % UR3e L1..L6 (m)
    [P, R] = chain(theta_hw, L);
    fprintf('tool z axis in base frame: [%.3f %.3f %.3f]\n', R(:,3));
    fprintf('flange position (m): [%.3f %.3f %.3f]\n', P(:,end));
    for alt = {[0 -90 -90 -90 90 0], [20 -60 -100 -110 90 45], [0 -70 -110 -90 60 0]}
        [~, Ra] = chain(alt{1}, L); fprintf('  [%s] -> tool z [%.3f %.3f %.3f]\n', num2str(alt{1}), Ra(:,3));
    end
    h = P(1,:); v = P(3,:);                     % side view in the base x-z plane
    tcp = 0.174; tip = [h(end); v(end)] + tcp*[R(1,3); R(3,3)];
    f = figure('Visible','off','Color','w','Position',[100 100 900 640]); ax = axes(f); hold(ax,'on'); axis(ax,'equal'); axis(ax,'off');
    line(ax,[-0.22 0.52],[0 0],'Color',[0.35 0.35 0.35],'LineWidth',3);                 % table
    line(ax,h,v,'Color',[0.25 0.45 0.75],'LineWidth',9);                                 % links
    line(ax,[h(end) tip(1)],[v(end) tip(2)],'Color',[0.3 0.3 0.3],'LineWidth',7);       % gripper body
    fw = 0.03; line(ax,tip(1)+[-fw -fw],tip(2)+[0 0.05],'Color','k','LineWidth',4); line(ax,tip(1)+[fw fw],tip(2)+[0 0.05],'Color','k','LineWidth',4);
    line(ax,tip(1)+[-fw fw],tip(2)+[0.05 0.05],'Color','k','LineWidth',4);
    plot(ax,h([2 3 4]),v([2 3 4]),'o','MarkerSize',17,'MarkerFaceColor','w','MarkerEdgeColor',[0.1 0.2 0.45],'LineWidth',2.5);
    rectangle(ax,'Position',[-0.06 0 0.12 0.03],'FaceColor',[0.25 0.45 0.75],'EdgeColor','none');
    rectangle(ax,'Position',[tip(1)-0.02 0 0.04 0.04],'FaceColor',[0.85 0.33 0.1],'EdgeColor','none');   % cube
    t = @(x,y,s,varargin) text(ax,x,y,s,'FontSize',15,'FontName','Helvetica',varargin{:});
    t(h(2)-0.035,v(2),'shoulder (joint 2), bent','HorizontalAlignment','right');
    t(h(3)-0.03,v(3)+0.03,'elbow (joint 3), bent','HorizontalAlignment','right');
    t(h(end)+0.04,v(end)+0.03,'tool flange facing down');
    t(tip(1)+0.05,tip(2)+0.04,'gripper');
    t(tip(1)+0.035,0.02,'cube');
    t(-0.21,-0.025,'table');
    t(-0.075,0.045,'base','HorizontalAlignment','right');
    xlim(ax,[-0.34 0.54]); ylim(ax,[-0.05 0.55]);
    exportgraphics(f, fullfile(fileparts(mfilename('fullpath')),'figure1_ready.png'), 'Resolution', 200);
end

function [P, R] = chain(theta_hw, L)
    th = deg2rad(theta_hw - [0 -90 0 -90 0 0]);
    L1=L(1); L2=L(2); L3=L(3); L4=L(4); L5=L(5); L6=L(6);
    S = [0 0 1 0 0 0; 0 -1 0 L1 0 0; 0 -1 0 L1+L2 0 0; 0 -1 0 L1+L2+L3 0 0; 0 0 1 -L4 0 0; 0 -1 0 L1+L2+L3+L5 0 0];
    M = [-1 0 0 0; 0 0 -1 -(L4+L6); 0 -1 0 L1+L2+L3+L5; 0 0 0 1];
    q = [0 0 0; 0 0 L1; 0 0 L1+L2; 0 0 L1+L2+L3; 0 -L4 L1+L2+L3; 0 -L4 L1+L2+L3+L5; 0 -(L4+L6) L1+L2+L3+L5].';
    T = eye(4); P = zeros(3,7); P(:,1) = q(:,1);
    for i = 1:6
        w = S(i,1:3); v = S(i,4:6);
        T = T * expm([0 -w(3) w(2) v(1); w(3) 0 -w(1) v(2); -w(2) w(1) 0 v(3); 0 0 0 0] * th(i));
        p = T * [q(:,i+1); 1]; P(:,i+1) = p(1:3);
    end
    Tend = T * M; R = Tend(1:3,1:3);
end
