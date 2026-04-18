const MapView = ({ alerts }) => {
  const pins = alerts.slice(0, 6);
  const pinPositions = [
    { top: "18%", left: "32%" },
    { top: "22%", left: "60%" },
    { top: "45%", left: "42%" },
    { top: "55%", left: "68%" },
    { top: "68%", left: "28%" },
    { top: "35%", left: "18%" },
  ];

  return (
    <div className="map-view">
      <div className="map-overlay">
        {pins.length === 0 ? (
          <div className="map-empty">Live crisis map will show recent alerts here.</div>
        ) : (
          pins.map((alert, index) => {
            const pos = pinPositions[index % pinPositions.length];
            return (
              <div
                key={index}
                className={`map-pin ${alert.priority?.toLowerCase() || "high"}`}
                style={{ top: pos.top, left: pos.left }}
              >
                <span>{alert.crisis_type}</span>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};
