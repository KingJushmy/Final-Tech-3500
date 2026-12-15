function LogViewer({
  result
}) {

  if (!result)
    return null;

  return (
    <div className="logs">

      <h2>
        Final Result
      </h2>

      <pre>
        {JSON.stringify(
          result,
          null,
          2
        )}
      </pre>

    </div>
  );
}

export default LogViewer;
